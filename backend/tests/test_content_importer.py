"""Database integration tests. Use the existing rollback-only db_session fixture."""

from datetime import date

import pytest
from sqlalchemy import select

from portfolio_backend.content.importer import import_portfolio, run_import
from portfolio_backend.content.schemas import (
    CollectionContent,
    ImageContent,
    PortfolioContent,
    ProjectContent,
)
from portfolio_backend.models import Collection, Project, Tag, Technology


@pytest.fixture
def portfolio():
    return PortfolioContent(
        projects=[
            ProjectContent(
                slug="test-rail",
                name="Rail",
                short_description="Timetables",
                description="Train connections",
                start_date=date(2025, 1, 1),
                is_published=True,
                tags=["Transport", "Transport"],
                technologies=["Python", "PostgreSQL"],
                skills=["Engineering"],
                images=[ImageContent(file="board.png"), ImageContent(file="map.png")],
                links=[{"url": "https://example.org/rail", "description": "Demo"}],
            ),
            ProjectContent(
                slug="test-search",
                name="Search",
                short_description=None,
                description="Document search",
                start_date=date(2025, 2, 1),
                is_published=True,
                technologies=["Python"],
            ),
        ],
        collections=[
            CollectionContent(
                slug="test-highlights",
                name="Highlights",
                is_published=True,
                is_default=True,
                projects=["test-rail", "test-search"],
            ),
            CollectionContent(
                slug="test-engineering",
                name="Engineering",
                is_published=True,
                projects=["test-search"],
            ),
        ],
    )


@pytest.fixture
def image_paths():
    return {"test-rail": ["test-rail/board.webp", "test-rail/map.webp"]}


def get_project(session, slug="test-rail"):
    return session.scalars(select(Project).where(Project.slug == slug)).one()


def get_collection(session, slug="test-highlights"):
    return session.scalars(select(Collection).where(Collection.slug == slug)).one()


def test_creates_projects_and_reuses_lookups(db_session, portfolio, image_paths):
    result = import_portfolio(db_session, portfolio, image_paths)
    db_session.expire_all()

    assert result.projects["created"] == 2
    assert result.collections["created"] == 2
    rail = get_project(db_session)
    search = get_project(db_session, "test-search")
    assert [tag.name for tag in rail.tags] == ["Transport"]
    assert [skill.name for skill in rail.skills] == ["Engineering"]
    assert {tech.name for tech in rail.technologies} == {"Python", "PostgreSQL"}
    python = db_session.scalars(select(Technology).where(Technology.name == "Python")).one()
    assert python in rail.technologies and python in search.technologies
    assert rail.cover_image.blob_path == image_paths["test-rail"][0]
    assert rail.links[0].url == "https://example.org/rail"


def test_repeat_import_is_unchanged(db_session, portfolio, image_paths):
    import_portfolio(db_session, portfolio, image_paths)
    original_id = get_project(db_session).id
    db_session.expire_all()
    result = import_portfolio(db_session, portfolio, image_paths)

    assert result.projects == {"unchanged": 2}
    assert result.collections == {"unchanged": 2}
    assert get_project(db_session).id == original_id


def test_updates_one_project_by_slug(db_session, portfolio, image_paths):
    import_portfolio(db_session, portfolio, image_paths)
    original_id = get_project(db_session).id
    portfolio.projects[0].description = "Live departures"
    portfolio.projects[0].technologies.append("Redis")
    result = import_portfolio(db_session, portfolio, image_paths)
    db_session.expire_all()

    rail = get_project(db_session)
    assert result.projects == {"updated": 1, "unchanged": 1}
    assert result.collections == {"unchanged": 2}
    assert rail.id == original_id
    assert rail.description == "Live departures"
    assert {tech.name for tech in rail.technologies} == {"Python", "PostgreSQL", "Redis"}


def test_removing_tag_preserves_lookup(db_session, portfolio, image_paths):
    import_portfolio(db_session, portfolio, image_paths)
    tag_id = get_project(db_session).tags[0].id
    portfolio.projects[0].tags.clear()
    result = import_portfolio(db_session, portfolio, image_paths)
    db_session.expire_all()

    assert result.projects["updated"] == 1
    assert get_project(db_session).tags == []
    assert db_session.get(Tag, tag_id).name == "Transport"


def test_replaces_cover_and_removes_old_rows(db_session, portfolio, image_paths):
    import_portfolio(db_session, portfolio, image_paths)
    rail = get_project(db_session)
    assert rail.cover_image.position == 1
    assert len(rail.images) == 2 and len(rail.links) == 1

    portfolio.projects[0].images = [ImageContent(file="new.png", title="New")]
    portfolio.projects[0].links.clear()
    result = import_portfolio(db_session, portfolio, {"test-rail": ["test-rail/new.webp"]})

    # Access previously loaded relationships without expiring them in the test.
    assert result.projects["updated"] == 1
    assert rail.links == []
    assert len(rail.images) == 1
    assert rail.cover_image.blob_path == "test-rail/new.webp"
    assert rail.cover_image.title == "New"


def test_draft_preserves_previous_image_rows(db_session, portfolio, image_paths):
    import_portfolio(db_session, portfolio, image_paths)
    portfolio.projects[0].is_published = False
    import_portfolio(db_session, portfolio, {})
    db_session.expire_all()

    rail = get_project(db_session)
    assert not rail.is_published
    assert sorted(image.blob_path for image in rail.images) == sorted(image_paths["test-rail"])


@pytest.mark.parametrize("paths", [[], ["a.webp"], ["a.webp", " "], ["a", "b", "c"]])
def test_invalid_paths_fail_before_writes(db_session, portfolio, paths):
    with pytest.raises(ValueError, match="test-rail"):
        import_portfolio(db_session, portfolio, {"test-rail": paths})
    assert db_session.scalar(select(Project).where(Project.slug == "test-rail")) is None


def test_reorders_collection_and_switches_default(db_session, portfolio, image_paths):
    import_portfolio(db_session, portfolio, image_paths)
    highlights, engineering = portfolio.collections
    highlights.projects.reverse()
    highlights.is_default = False
    engineering.is_default = True
    portfolio.collections.reverse()
    import_portfolio(db_session, portfolio, image_paths)
    db_session.expire_all()

    previous = get_collection(db_session)
    current = get_collection(db_session, "test-engineering")
    assert not previous.is_default and current.is_default
    assert (current.position, previous.position) == (1, 2)
    assert [(item.position, item.project.slug) for item in previous.project_assignments] == [
        (1, "test-search"), (2, "test-rail")
    ]


def test_absent_content_is_retained_with_warnings(db_session, portfolio, image_paths):
    import_portfolio(db_session, portfolio, image_paths)
    portfolio.projects.pop()
    portfolio.collections.pop()
    portfolio.collections[0].projects = ["test-rail"]
    result = import_portfolio(db_session, portfolio, image_paths)
    db_session.expire_all()

    assert "Project absent from YAML, retained: test-search" in result.warnings
    assert "Collection absent from YAML, retained: test-engineering" in result.warnings
    assert get_project(db_session, "test-search").is_published
    assert get_collection(db_session, "test-engineering").is_published
    assert len(get_collection(db_session).project_assignments) == 1


def test_dry_run_rolls_back(db_session, portfolio, image_paths):
    # run_import owns a separate session. Never call it with dry_run=False here.
    result = run_import(db_session.get_bind(), portfolio, image_paths, dry_run=True)
    assert result.projects["created"] == 2
    assert db_session.scalar(select(Project).where(Project.slug == "test-rail")) is None
    assert db_session.scalar(select(Collection).where(Collection.slug == "test-highlights")) is None


def test_late_failure_rolls_back_flushed_projects(db_session, portfolio, image_paths):
    # Simulate a broken reference after validation to fail during collection sync.
    portfolio.collections[0].projects.append("missing-project")
    with pytest.raises(KeyError, match="missing-project"):
        with db_session.begin_nested():
            import_portfolio(db_session, portfolio, image_paths)

    assert db_session.scalar(select(Project).where(Project.slug == "test-rail")) is None
    assert db_session.scalar(select(Collection).where(Collection.slug == "test-highlights")) is None
