# Portfolio

A personal portfolio for exploring my projects, the roles I took on and the technologies I used. Visitors can browse curated collections, search projects and share a filtered view by copying its URL.

**[Explore the live portfolio ↗](https://stephanboner.ch/)**

[![Stephan Boner’s homepage showing the Smart Earbuds and friendsracket projects](docs/portfolio-home.jpg)](https://stephanboner.ch/)

## Run locally

Install Docker with Compose, Make and [uv](https://docs.astral.sh/uv/). From the repository root, run

```sh
make setup
make docker-up
```

Open the [portfolio](http://localhost:8080) or explore the [FastAPI docs](http://localhost:8000/docs). Setup creates a local `.env` if needed, migrates the databases and runs the tests. A fresh database starts with an empty project list.

## Architecture

![The browser reads projects through FastAPI and loads images directly from Azure. The local CLI uploads images to Azure and writes to PostgreSQL over SSH.](docs/architecture.svg)

Caddy terminates HTTPS on the Hetzner server. The browser fetches images directly from Azure Blob Storage. Publishing runs on my laptop through a temporary SSH tunnel to PostgreSQL, so content updates need no frontend rebuild.

- **Frontend:** React, TypeScript and Vite. Nginx serves the app and forwards `/api` requests to FastAPI.
- **Backend:** FastAPI exposes published projects and collections. SQLAlchemy manages PostgreSQL data and Alembic handles schema migrations.
- **Content:** A Python CLI validates YAML with Pydantic, converts images to WebP and uses content hashes in filenames so browsers can cache images across releases.

## Import projects

Try the [example content](examples/content/) or point Make at a separate content directory with `export CONTENT_DIR=../portfolio-content`.

| Command | Behaviour |
| --- | --- |
| `make content-validate` | Checks YAML and images locally, including drafts. |
| `make content-preview` | Simulates the database import and rolls it back. Skips uploads. |
| `make content-apply` | Uploads new images for published projects, then commits the database import. |

Only the last step needs Azure when publishing images. Sign in with `az login` using an account with blob write access. Set these values in the root `.env` for a container whose images are publicly readable.

```dotenv
AZURE_STORAGE_ACCOUNT_URL=https://<account>.blob.core.windows.net
AZURE_STORAGE_CONTAINER=projects
VITE_IMAGE_BASE_URL=https://<account>.blob.core.windows.net/projects
```

Run `make docker-up` again after changing the image URL. Vite embeds it at build time.

The importer matches projects and collections by slug. Removing an entry from YAML leaves it in the database. To hide it, set `is_published: false` and apply again. Previously uploaded blobs remain public.

## Development

Run `make test` for backend tests, `make coverage` for coverage or `make help` for more commands. Stop the stack with `make docker-down`.

## Deployment

See the [deployment guide](deploy.md) for Azure storage, server setup and publishing over SSH.
