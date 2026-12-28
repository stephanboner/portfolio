import pytest
from datetime import date
from sqlalchemy.exc import IntegrityError

from portfolio_backend.models import Project, Tag, ProjectImage


def test_insert_project(db_session):
    project = Project(
        slug="integration-test",
        name="Integration Test",
        description="Testing database persistence",
        start_date=date(2026, 1, 1),
    )

    db_session.add(project)
    db_session.flush()

    assert project.id is not None
    assert project.is_published is False
    assert project.updated_at is not None


def test_duplicate_tag(db_session):
    tag1 = Tag(name="Python")
    tag2 = Tag(name="Python")

    db_session.add(tag1)
    db_session.flush()

    db_session.add(tag2)

    with pytest.raises(IntegrityError):
        db_session.flush()


def test_wrong_end_date(db_session):
    start_date = date(2026, 9, 1)
    end_date = date(2026, 8, 1)

    project = Project(
        slug="enddate-test",
        name="Enddate Test",
        description="Testing the enddate",
        start_date=start_date,
        end_date=end_date,
    )

    db_session.add(project)
    with pytest.raises(IntegrityError):
        db_session.flush()


def test_invalid_image_position(db_session):
    project = Project(
        slug="invalid-image",
        name="Invalid Image",
        description="Testing an invalid image position",
        start_date=date(2026, 1, 1),
    )

    image = ProjectImage(blob_path="path://", position=6)

    project.images.append(image)

    db_session.add(project)

    with pytest.raises(IntegrityError):
        db_session.flush()


def test_short_description_empty(db_session):
    project = Project(
        slug="short-description-empty",
        name="Integration Test",
        description="Testing short description",
        start_date=date(2026, 1, 1),
    )

    db_session.add(project)
    db_session.flush()

    assert project.id is not None
    assert project.updated_at is not None
    assert project.short_description is None


def test_short_description_200(db_session):
    project = Project(
        slug="short-description-200",
        name="Integration Test",
        description="Testing short description",
        start_date=date(2026, 1, 1),
        short_description="a" * 200,
    )

    db_session.add(project)
    db_session.flush()

    assert project.id is not None
    assert project.updated_at is not None
    assert project.short_description is not None


def test_short_description_201(db_session):
    project = Project(
        slug="short-description-201",
        name="Integration Test",
        description="Testing short description",
        start_date=date(2026, 1, 1),
        short_description="a" * 201,
    )

    db_session.add(project)

    with pytest.raises(IntegrityError):
        db_session.flush()


def test_duplicate_project_slug(db_session):
    project1 = Project(
        slug="duplicate-slug",
        name="Duplicate Slug Project 1",
        description="Testing duplicate slug",
        start_date=date(2026, 1, 1),
    )

    project2 = Project(
        slug="duplicate-slug",
        name="uplicate Slug Project 2",
        description="Testing duplicate slug",
        start_date=date(2026, 1, 1),
    )

    db_session.add(project1)
    db_session.add(project2)

    with pytest.raises(IntegrityError):
        db_session.flush()
