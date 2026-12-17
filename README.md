# Portfolio

This is a personal project to demonstrate the personal project portfolio in an attractive and interactive way.

Run it with the following command:
```docker compose up -d```

Start filling the DB manually with the following SQL commands
```
INSERT INTO projects (name, description, start_date, end_date, is_published, organisation, role) VALUES ('Portfolio', 'A Portfolio which shows my Work.', '2026-12-01', null, TRUE, 'Private', 'Architect');
INSERT INTO projects (name, description, start_date, end_date, is_published, organisation, role) VALUES ('Portfolio', 'A Portfolio which shows my Work.', '2026-12-01’, NONE, TRUE, 'Private', 'Architect');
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
- FastAPI
- Python
- PostgreSQL
