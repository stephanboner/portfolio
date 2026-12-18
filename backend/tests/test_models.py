from datetime import date

from portfolio_backend.models import Project


def test_project_creation():
    project = Project(
        name="Test Project",
        description="Test Description",
        start_date=date(2026, 1, 1),
        is_published=False
    )

    assert project.name == "Test Project"
    assert project.is_published is False
    assert project.id is None
