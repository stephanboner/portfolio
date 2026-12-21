# Portfolio

This is a WebApp to demonstrate the personal project portfolio in an attractive and interactive way.

To get started, make sure you've got docker, docker compose as well as uv installed, type `make setup` and let the worker setup everything. run the app locally with `make backend` and access the api under `https://127.0.0.1:8000/docs`. Find more commands with `make help`.


## Database
Add some entries into the db for some more fun :)
```docker compose exec postgres psql -U db_user -d portfolio```


```
INSERT INTO projects (name, description, start_date, end_date, is_published, organisation, role) VALUES ('Portfolio', 'A Portfolio which shows my Work.', '2026-12-01', null, TRUE, 'Private', 'Architect');
INSERT INTO tags (name) VALUES ('Fullstack');
INSERT INTO skills (name) VALUES ('Software Engineering');
INSERT INTO technologies (name) VALUES ('Python');
INSERT INTO project_links (url, description, project_id) VALUES ('https://stephanboner.ch', 'Website URL', 1);
INSERT INTO project_technologies VALUES (1,1);
...
```

or with the following cURL-Requests
```tbd```


TechStack
- Python
- FastAPI
- Pydantic
- SQLAlchemy
- PostgreSQL
- Alembic
- pytest
- uv
- Docker
- Docker Compose
- Make