from datetime import date

from fastapi.testclient import TestClient

from portfolio_backend.models import Project, Tag, Skill, ProjectImage
from portfolio_backend.main import app

client = TestClient(app)

def test_health():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}

def test_project_string():
    response = client.get("/projects/abc")

    assert response.status_code == 422
    assert response.json() == {"detail":[{"type":"int_parsing","loc":["path","project_id"],"msg":"Input should be a valid integer, unable to parse string as an integer","input":"abc"}]}

def test_project_zero():
    response = client.get("/projects/0")

    assert response.status_code == 422
    assert response.json() == {"detail":[{"type":"greater_than","loc":["path","project_id"],"msg":"Input should be greater than 0","input":"0","ctx":{"gt":0}}]}

def test_unknown_endpoint():
    response = client.get("/unknown")

    assert response.status_code == 404
    assert response.json() == {"detail":"Not Found"}

def test_long_search_string():
    long_string = "a" * 201
    response = client.get(f"/projects?search={long_string}")

    assert response.status_code == 422
    assert response.json() == {"detail":[{"type":"string_too_long","loc":["query","search"],"msg":"String should have at most 200 characters","input":long_string,"ctx":{"max_length":200}}]}

def test_get_published_project(api_client, db_session):
    project = Project(
        name="API Test Project",
        description="Testing the API",
        start_date=date(2026, 1, 1),
        is_published=True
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
        name="API Test Project",
        description="Testing the API",
        start_date=date(2026, 1, 1),
        is_published=False
    )

    db_session.add(project)
    db_session.flush()
    response = api_client.get(f"/projects/{project.id}")

    assert response.status_code == 404
    assert response.json() == {"detail":"Project not found"}

def test_get_nonexistent_project(api_client):
    response = api_client.get("/projects/999999")
    assert response.status_code == 404
    assert response.json() == {"detail":"Project not found"}

def test_project_list_excludes_unpublished(api_client, db_session):
    project1 = Project(
        name="API Test Project",
        description="Testing the API",
        start_date=date(2026, 1, 1),
        is_published=False
    )

    project2 = Project(
        name="API Test Project",
        description="Testing the API",
        start_date=date(2026, 1, 1),
        is_published=True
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
        name="API Test Project",
        description="Testing the API",
        start_date=date(2026, 1, 1),
        is_published=True,
        tags=[tag1]
    )

    project2 = Project(
        name="API Test Project",
        description="Testing the API",
        start_date=date(2026, 1, 1),
        is_published=True,
        tags=[tag2]
    )

    db_session.add(project1)
    db_session.add(project2)
    db_session.flush()

    response = api_client.get(f"/projects?tags={tag1.name}")
    for project in response.json():
        assert project["id"] != project2.id

def test_project_search(api_client, db_session):
    project1 = Project(
        name="API Test Project Hallo",
        description="Testing the API",
        organisation="Test Org",
        role="Test Role",
        start_date=date(2026, 1, 1),
        is_published=True,
    )

    project2 = Project(
        name="API Test Project",
        description="Testing the API Hallo",
        organisation="Test Org",
        role="Test Role",
        start_date=date(2026, 1, 1),
        is_published=True,
    )

    project3 = Project(
            name="API Test Project",
            description="Testing the API",
            organisation="Test Org Hallo",
            role="Test Role",
            start_date=date(2026, 1, 1),
            is_published=True,
    )

    project4 = Project(
            name="API Test Project",
            description="Testing the API",
            organisation="Test Org",
            role="Test Role Hallo",
            start_date=date(2026, 1, 1),
            is_published=True,
    )

    project5 = Project(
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
        name="API Test Project",
        description="Testing the API",
        start_date=date(2026, 1, 1),
        is_published=True,
        skills=[skill1],
        tags=[tag1]
    )

    project2 = Project(
        name="API Test Project",
        description="Testing the API",
        start_date=date(2026, 1, 1),
        is_published=True,
        skills=[skill2],
        tags=[tag2]
    )

    project3 = Project(
        name="API Test Project",
        description="Testing the API",
        start_date=date(2026, 1, 1),
        is_published=True,
        skills=[skill1],
        tags=[tag2]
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
        name="API Test Project Hallo",
        description="Testing the API",
        start_date=date(2026, 1, 1),
        is_published=True,
        tags=[tag1]
    )
    
    project2 = Project(
        name="API Test Project",
        description="Testing the API Hallo",
        start_date=date(2026, 1, 1),
        is_published=False,
        tags=[tag2]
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
        position=1
    )

    project = Project(
        name="API Test Project",
        description="Testing the API",
        start_date=date(2026, 1, 1),
        is_published=True,
        images=[image]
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
        position=2  # Not position 1, so it won't be the cover image
    )

    project = Project(
        name="API Test Project",
        description="Testing the API",
        start_date=date(2026, 1, 1),
        is_published=True,
        images=[image]
    )

    db_session.add(project)
    db_session.flush()

    response = api_client.get(f"/projects/{project.id}")
    assert response.status_code == 200
    assert response.json()["cover_image"] is None