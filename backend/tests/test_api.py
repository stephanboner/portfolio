from datetime import date
from uuid import uuid4

import pytest
from sqlalchemy import update

from fastapi.testclient import TestClient

from portfolio_backend.models import (
    Project,
    Tag,
    Skill,
    Technology,
    ProjectImage,
    ProjectCollection,
    Collection,
)
from portfolio_backend.main import app

client = TestClient(app)


def test_health():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_project_string():
    response = client.get("/projects/abc")

    assert response.status_code == 422
    assert response.json() == {
        "detail": [
            {
                "type": "int_parsing",
                "loc": ["path", "project_id"],
                "msg": "Input should be a valid integer, unable to parse string as an integer",
                "input": "abc",
            }
        ]
    }


def test_project_zero():
    response = client.get("/projects/0")

    assert response.status_code == 422
    assert response.json() == {
        "detail": [
            {
                "type": "greater_than",
                "loc": ["path", "project_id"],
                "msg": "Input should be greater than 0",
                "input": "0",
                "ctx": {"gt": 0},
            }
        ]
    }


def test_unknown_endpoint():
    response = client.get("/unknown")

    assert response.status_code == 404
    assert response.json() == {"detail": "Not Found"}


def test_long_search_string():
    long_string = "a" * 201
    response = client.get(f"/projects?search={long_string}")

    assert response.status_code == 422
    assert response.json() == {
        "detail": [
            {
                "type": "string_too_long",
                "loc": ["query", "search"],
                "msg": "String should have at most 200 characters",
                "input": long_string,
                "ctx": {"max_length": 200},
            }
        ]
    }


def test_get_published_project(api_client, db_session):
    project = Project(
        slug="api-test",
        name="API Test Project",
        description="Testing the API",
        start_date=date(2026, 1, 1),
        is_published=True,
    )

    db_session.add(project)
    db_session.flush()

    response = api_client.get(f"/projects/{project.id}")

    assert response.status_code == 200
    assert response.json()["id"] == project.id
    assert response.json()["name"] == project.name
    assert "is_published" not in response.json()


def test_get_unpublished_project(api_client, db_session):
    project = Project(
        slug="api-test",
        name="API Test Project",
        description="Testing the API",
        start_date=date(2026, 1, 1),
        is_published=False,
    )

    db_session.add(project)
    db_session.flush()
    response = api_client.get(f"/projects/{project.id}")

    assert response.status_code == 404
    assert response.json() == {"detail": "Project not found"}


def test_get_nonexistent_project(api_client):
    response = api_client.get("/projects/999999")
    assert response.status_code == 404
    assert response.json() == {"detail": "Project not found"}


def test_project_list_excludes_unpublished(api_client, db_session):
    project1 = Project(
        slug="api-test-1",
        name="API Test Project",
        description="Testing the API",
        start_date=date(2026, 1, 1),
        is_published=False,
    )

    project2 = Project(
        slug="api-test-2",
        name="API Test Project",
        description="Testing the API",
        start_date=date(2026, 1, 1),
        is_published=True,
    )

    db_session.add(project1)
    db_session.add(project2)
    db_session.flush()

    response = api_client.get("/projects")
    for project in response.json():
        assert project["id"] != project1.id


def test_project_filter_by_tag(api_client, db_session):
    tag1 = Tag(name="Tag 1")
    tag2 = Tag(name="Tag 2")

    project1 = Project(
        slug="api-test-1",
        name="API Test Project",
        description="Testing the API",
        start_date=date(2026, 1, 1),
        is_published=True,
        tags=[tag1],
    )

    project2 = Project(
        slug="api-test-2",
        name="API Test Project",
        description="Testing the API",
        start_date=date(2026, 1, 1),
        is_published=True,
        tags=[tag2],
    )

    db_session.add(project1)
    db_session.add(project2)
    db_session.flush()

    response = api_client.get(f"/projects?tags={tag1.name}")
    for project in response.json():
        assert project["id"] != project2.id


def test_project_search(api_client, db_session):
    project1 = Project(
        slug="api-test-1",
        name="API Test Project Hallo",
        description="Testing the API",
        organisation="Test Org",
        role="Test Role",
        start_date=date(2026, 1, 1),
        is_published=True,
    )

    project2 = Project(
        slug="api-test-2",
        name="API Test Project",
        description="Testing the API Hallo",
        organisation="Test Org",
        role="Test Role",
        start_date=date(2026, 1, 1),
        is_published=True,
    )

    project3 = Project(
        slug="api-test-3",
        name="API Test Project",
        description="Testing the API",
        organisation="Test Org Hallo",
        role="Test Role",
        start_date=date(2026, 1, 1),
        is_published=True,
    )

    project4 = Project(
        slug="api-test-4",
        name="API Test Project",
        description="Testing the API",
        organisation="Test Org",
        role="Test Role Hallo",
        start_date=date(2026, 1, 1),
        is_published=True,
    )

    project5 = Project(
        slug="api-test-5",
        name="API Test Project",
        description="Testing the API",
        organisation="Test Org",
        role="Test Role",
        start_date=date(2026, 1, 1),
        is_published=True,
    )

    db_session.add(project1)
    db_session.add(project2)
    db_session.add(project3)
    db_session.add(project4)
    db_session.add(project5)
    db_session.flush()

    response = api_client.get(f"/projects?search=Hallo")
    valid_ids = {project1.id, project2.id, project3.id, project4.id}
    for project in response.json():
        assert project["id"] in valid_ids
        assert project["id"] != project5.id


def test_combined_filters(api_client, db_session):
    tag1 = Tag(name="Tag 1")
    tag2 = Tag(name="Tag 2")
    skill1 = Skill(name="Skill 1")
    skill2 = Skill(name="Skill 2")
    project1 = Project(
        slug="api-test-1",
        name="API Test Project",
        description="Testing the API",
        start_date=date(2026, 1, 1),
        is_published=True,
        skills=[skill1],
        tags=[tag1],
    )

    project2 = Project(
        slug="api-test-2",
        name="API Test Project",
        description="Testing the API",
        start_date=date(2026, 1, 1),
        is_published=True,
        skills=[skill2],
        tags=[tag2],
    )

    project3 = Project(
        slug="api-test-3",
        name="API Test Project",
        description="Testing the API",
        start_date=date(2026, 1, 1),
        is_published=True,
        skills=[skill1],
        tags=[tag2],
    )

    db_session.add(project1)
    db_session.add(project2)
    db_session.add(project3)
    db_session.flush()

    response1 = api_client.get(f"/projects?tags={tag1.name}&skills={skill1.name}")
    response2 = api_client.get(f"/projects?tags={tag2.name}&skills={skill2.name}")
    response3 = api_client.get(f"/projects?tags={tag2.name}&skills={skill1.name}")

    assert len(response1.json()) == 1
    assert response1.json()[0]["id"] == project1.id

    assert len(response2.json()) == 1
    assert response2.json()[0]["id"] == project2.id

    assert len(response3.json()) == 1
    assert response3.json()[0]["id"] == project3.id


def test_tags_exclude_unpublished(api_client, db_session):
    tag1 = Tag(name="Tag 1")
    tag2 = Tag(name="Tag 2")

    project1 = Project(
        slug="api-test-1",
        name="API Test Project Hallo",
        description="Testing the API",
        start_date=date(2026, 1, 1),
        is_published=True,
        tags=[tag1],
    )

    project2 = Project(
        slug="api-test-2",
        name="API Test Project",
        description="Testing the API Hallo",
        start_date=date(2026, 1, 1),
        is_published=False,
        tags=[tag2],
    )

    db_session.add(project1)
    db_session.add(project2)
    db_session.flush()

    response = api_client.get("/tags")
    tag_names = [tag for tag in response.json()]
    assert tag1.name in tag_names
    assert tag2.name not in tag_names


def test_project_cover_image(api_client, db_session):
    image = ProjectImage(
        blob_path="path/to/image.jpg",
        title="Cover Image",
        alt_text="An image",
        position=1,
    )

    project = Project(
        slug="api-test",
        name="API Test Project",
        description="Testing the API",
        start_date=date(2026, 1, 1),
        is_published=True,
        images=[image],
    )

    db_session.add(project)
    db_session.flush()

    response = api_client.get(f"/projects/{project.id}")
    assert response.status_code == 200
    assert response.json()["cover_image"]["blob_path"] == image.blob_path


def test_project_without_cover_image(api_client, db_session):

    image = ProjectImage(
        blob_path="path/to/image.jpg",
        title="Cover Image",
        alt_text="An image",
        position=2,  # Not position 1, so it won't be the cover image
    )

    project = Project(
        slug="api-test",
        name="API Test Project",
        description="Testing the API",
        start_date=date(2026, 1, 1),
        is_published=True,
        images=[image],
    )

    db_session.add(project)
    db_session.flush()

    response = api_client.get(f"/projects/{project.id}")
    assert response.status_code == 200
    assert response.json()["cover_image"] is None


# New Collection Tests


def collection(position=10, *, published=True):
    return Collection(
        name=f"Collection {position}",
        slug=f"test-{uuid4().hex}",
        position=position,
        is_published=published,
    )


def project(year=2025, *, published=True):
    return Project(
        slug=f"test-{uuid4().hex}",
        name=f"Project {year}",
        description="Example",
        start_date=date(year, 1, 1),
        is_published=published,
    )


def assign(group, item, position=10):
    group.project_assignments.append(ProjectCollection(project=item, position=position))


def get_list(client, path, **params):
    response = client.get(path, params=params)
    assert response.status_code == 200, response.text
    data = response.json()
    assert isinstance(data, list)
    return data


def project_ids(client, **params):
    return [row["id"] for row in get_list(client, "/projects", **params)]


def test_collections_public_fields_and_order(api_client, db_session):
    # Existing defaults are restored by the fixture's rollback.
    db_session.execute(
        update(Collection)
        .where(Collection.is_default.is_(True))
        .values(is_default=False)
    )
    later, first, tied = collection(20), collection(10), collection(10)
    first.is_default = True
    for group in (later, first, tied):
        assign(group, project())
        db_session.add(group)
        db_session.flush()
    slugs = {later.slug, first.slug, tied.slug}
    rows = [row for row in get_list(api_client, "/collections") if row["slug"] in slugs]
    assert rows == [
        {"slug": group.slug, "name": group.name, "is_default": group is first}
        for group in (first, tied, later)
    ]


def test_collections_hide_empty_private_and_draft_only(api_client, db_session):
    visible, empty, private, drafts = (
        collection(),
        collection(20),
        collection(30, published=False),
        collection(40),
    )
    assign(visible, project())
    assign(visible, project(2024), 20)
    assign(private, project())
    assign(drafts, project(published=False))
    db_session.add_all([visible, empty, private, drafts])
    db_session.flush()
    slugs = [row["slug"] for row in get_list(api_client, "/collections")]
    assert slugs.count(visible.slug) == 1
    assert {empty.slug, private.slug, drafts.slug}.isdisjoint(slugs)


def test_collection_order_and_visibility(api_client, db_session):
    group, other = collection(), collection(20)
    older, newer = project(2021), project(2026)
    assign(group, newer, 30)
    assign(group, project(published=False), 20)
    assign(group, older, 10)
    assign(other, newer, 10)
    assign(other, older, 20)
    assign(other, project(), 30)
    db_session.add_all([group, other])
    db_session.flush()
    assert project_ids(api_client, collection=group.slug) == [older.id, newer.id]
    assert project_ids(api_client, collection=other.slug)[:2] == [newer.id, older.id]


def test_private_and_unknown_collection_return_empty(api_client, db_session):
    private = collection(published=False)
    assign(private, project())
    db_session.add(private)
    db_session.flush()
    assert project_ids(api_client, collection=private.slug) == []
    assert project_ids(api_client, collection=f"missing-{uuid4().hex}") == []


def test_without_collection_keeps_unassigned_and_avoids_duplicates(
    api_client, db_session
):
    a, b = collection(), collection(20)
    shared, unassigned, draft = project(2023), project(2026), project(published=False)
    assign(a, shared)
    assign(b, shared)
    db_session.add_all([a, b, unassigned, draft])
    db_session.flush()
    ids = project_ids(api_client)
    own = {shared.id, unassigned.id, draft.id}
    assert [value for value in ids if value in own] == [unassigned.id, shared.id]


@pytest.mark.parametrize("field", ["tags", "technologies", "skills", "search"])
def test_collection_intersects_manual_filter(api_client, db_session, field):
    group = collection()
    match, other, outside = project(), project(2024), project(2023)
    value = uuid4().hex[:12]
    if field == "search":
        match.short_description = outside.short_description = f"Summary {value.upper()}"
    else:
        model = {"tags": Tag, "technologies": Technology, "skills": Skill}[field]
        term = model(name=value)
        getattr(match, field).append(term)
        getattr(outside, field).append(term)
    assign(group, other, 10)
    assign(group, match, 20)
    db_session.add_all([group, outside])
    db_session.flush()
    assert project_ids(api_client, collection=group.slug, **{field: value}) == [
        match.id
    ]


@pytest.mark.parametrize("slug", ["", "x" * 101], ids=["empty", "too-long"])
def test_invalid_collection_slug(api_client, slug):
    response = api_client.get("/projects", params={"collection": slug})
    assert response.status_code == 422
    assert any(
        error["loc"] == ["query", "collection"] for error in response.json()["detail"]
    )
