from datetime import date
from uuid import uuid4

import pytest
from sqlalchemy import text, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from portfolio_backend.models import Collection, Project, ProjectCollection


def make_collection(position: int = 1) -> Collection:
    return Collection(slug=f"test-{uuid4().hex}", name="Test", position=position)


def make_project(name: str) -> Project:
    return Project(slug=name.lower().replace(" ", "-"), name=name, description="Test project", start_date=date(2026, 1, 1))


def assert_constraint(session: Session, name: str) -> None:
    """Check the exact PostgreSQL error. Each caller ends after the failed flush."""
    with pytest.raises(IntegrityError) as error:
        session.flush()
    assert error.value.orig.diag.constraint_name == name


def test_collection_defaults(db_session: Session):
    collection = make_collection()
    db_session.add(collection)
    db_session.flush()
    db_session.refresh(collection)
    assert collection.is_default is False
    assert collection.is_published is False


def test_unique_slug(db_session: Session):
    first, second = make_collection(1), make_collection(2)
    second.slug = first.slug
    db_session.add_all([first, second])
    assert_constraint(db_session, "collections_slug_key")


def test_positive_collection_position(db_session: Session):
    db_session.add(make_collection(0))
    assert_constraint(db_session, "ck_collections_position_positive")


def test_default_must_be_published(db_session: Session):
    collection = make_collection()
    collection.is_default = True
    collection.is_published = False
    db_session.add(collection)
    assert_constraint(db_session, "ck_collections_default_must_be_published")


def test_only_one_default(db_session: Session):
    # Clear any seeded default inside this test's transaction only.
    db_session.execute(
        update(Collection)
        .where(Collection.is_default.is_(True))
        .values(is_default=False)
    )
    first, second = make_collection(1), make_collection(2)
    for collection in (first, second):
        collection.is_published = True
        collection.is_default = True
    db_session.add(first)
    db_session.flush()
    db_session.add(second)
    assert_constraint(db_session, "uq_collections_default")


def test_multiple_non_defaults_allowed(db_session: Session):
    first, second = make_collection(1), make_collection(2)
    db_session.add_all([first, second])
    db_session.flush()
    assert first.id != second.id
    assert first.is_default is second.is_default is False


def test_project_can_only_appear_once_per_collection(db_session: Session):
    collection, project = make_collection(), make_project("A")
    for position in (1, 2):
        db_session.add(
            ProjectCollection(collection=collection, project=project, position=position)
        )
    assert_constraint(db_session, "project_collections_pkey")


def test_unique_position_in_collection(db_session: Session):
    collection = make_collection()
    for name in ("A", "B"):
        db_session.add(
            ProjectCollection(
                collection=collection, project=make_project(name), position=1
            )
        )
    assert_constraint(db_session, "uq_collection_position")


def test_same_position_in_different_collections(db_session: Session):
    project = make_project("A")
    for number in (1, 2):
        db_session.add(
            ProjectCollection(
                collection=make_collection(number), project=project, position=1
            )
        )
    db_session.flush()
    db_session.expire(project, ["collection_assignments"])
    assert len(project.collection_assignments) == 2


@pytest.fixture
def assigned_pair(db_session: Session) -> tuple[Collection, Project]:
    collection, project = make_collection(), make_project("A")
    db_session.add(
        ProjectCollection(collection=collection, project=project, position=1)
    )
    db_session.flush()
    return collection, project


def test_deleting_collection_preserves_project(db_session: Session, assigned_pair):
    collection, project = assigned_pair
    project_id, collection_id = project.id, collection.id
    # Unload the relationship so PostgreSQL handles ON DELETE CASCADE.
    db_session.expire(collection, ["project_assignments"])
    db_session.delete(collection)
    db_session.flush()
    db_session.expunge_all()
    assert db_session.get(Collection, collection_id) is None
    assert db_session.get(ProjectCollection, (project_id, collection_id)) is None
    assert db_session.get(Project, project_id) is not None


def test_removing_assignment_deletes_orphan(db_session: Session, assigned_pair):
    collection, project = assigned_pair
    project_id, collection_id = project.id, collection.id
    assignment = collection.project_assignments[0]
    collection.project_assignments.remove(assignment)
    db_session.flush()
    db_session.expunge_all()
    assert db_session.get(ProjectCollection, (project_id, collection_id)) is None
    assert db_session.get(Collection, collection_id) is not None
    assert db_session.get(Project, project_id) is not None


def test_swap_positions_with_deferred_constraint(db_session: Session, assigned_pair):
    collection, project = assigned_pair
    first = collection.project_assignments[0]
    second = ProjectCollection(
        collection=collection, project=make_project("B"), position=2
    )
    db_session.add(second)
    db_session.flush()
    db_session.execute(text("SET CONSTRAINTS uq_collection_position DEFERRED"))
    first.position = 2
    db_session.flush()  # Both assignments now have position 2.
    second.position = 1
    db_session.flush()
    db_session.execute(text("SET CONSTRAINTS uq_collection_position IMMEDIATE"))

    db_session.expire(collection, ["project_assignments"])
    assert [(a.project_id, a.position) for a in collection.project_assignments] == [
        (second.project_id, 1),
        (project.id, 2),
    ]


def test_incomplete_swap_fails_when_checked(db_session: Session, assigned_pair):
    collection, _ = assigned_pair
    db_session.execute(text("SET CONSTRAINTS uq_collection_position DEFERRED"))
    db_session.add(
        ProjectCollection(collection=collection, project=make_project("B"), position=1)
    )
    db_session.flush()
    with pytest.raises(IntegrityError) as error:
        db_session.execute(text("SET CONSTRAINTS uq_collection_position IMMEDIATE"))
    assert error.value.orig.diag.constraint_name == "uq_collection_position"