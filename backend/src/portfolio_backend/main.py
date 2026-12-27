from fastapi import FastAPI, Depends, HTTPException, Query, Request, Path
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import Session, selectinload
from sqlalchemy import text, select, or_
from typing import Annotated
import logging

from .database import get_db
from .models import Project, Tag, Skill, Technology, Collection, ProjectCollection
from .schemas import ProjectSummary, ProjectDetail, CollectionResponse

logger = logging.getLogger(__name__)
app = FastAPI(version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=False,
    allow_methods=["GET"],
    allow_headers=["*"],
)


@app.exception_handler(OperationalError)
async def database_exception_handler(request: Request, exc: OperationalError):
    logger.error("Database operation failed", exc_info=exc)

    return JSONResponse(
        status_code=503, content={"detail": "Service temporarily unavailable"}
    )


@app.get("/health")
def return_health():
    return {"status": "ok"}


@app.get("/health/db")
def database_health(db: Session = Depends(get_db)):
    db.execute(text("SELECT 1"))
    return {"status": "ok"}


@app.get("/projects", response_model=list[ProjectSummary])
def get_projects(
    db: Session = Depends(get_db),
    tags: Annotated[list[str] | None, Query(max_length=20)] = None,
    technologies: Annotated[list[str] | None, Query(max_length=20)] = None,
    skills: Annotated[list[str] | None, Query(max_length=20)] = None,
    search: Annotated[str | None, Query(min_length=1, max_length=200)] = None,
    collection: Annotated[str | None, Query(min_length=1, max_length=100)] = None,
):
    statement = (
        select(Project)
        .where(Project.is_published.is_(True))
        .options(
            selectinload(Project.cover_image),
            selectinload(Project.skills),
            selectinload(Project.tags),
            selectinload(Project.technologies),
        )
    )

    if collection:
        statement = (
            statement.join(Project.collection_assignments)
            .join(ProjectCollection.collection)
            .where(
                Collection.slug == collection,
                Collection.is_published.is_(True),
            )
            .order_by(ProjectCollection.position)
        )
    else:
        statement = statement.order_by(
            Project.start_date.desc(),
            Project.id.desc(),
        )

    if tags:
        statement = statement.where(Project.tags.any(Tag.name.in_(tags)))
    if technologies:
        statement = statement.where(
            Project.technologies.any(Technology.name.in_(technologies))
        )
    if skills:
        statement = statement.where(Project.skills.any(Skill.name.in_(skills)))

    if search:
        pattern = f"%{search}%"
        statement = statement.where(
            or_(
                Project.name.ilike(pattern),
                Project.description.ilike(pattern),
                Project.short_description.ilike(pattern),
                Project.organisation.ilike(pattern),
                Project.role.ilike(pattern),
            )
        )

    return db.scalars(statement).all()


@app.get("/projects/{project_id}", response_model=ProjectDetail)
def get_project(project_id: Annotated[int, Path(gt=0)], db: Session = Depends(get_db)):
    statement = (
        select(Project)
        .where(Project.id == project_id, Project.is_published.is_(True))
        .options(
            selectinload(Project.images),
            selectinload(Project.links),
            selectinload(Project.skills),
            selectinload(Project.tags),
            selectinload(Project.technologies),
        )
    )
    project = db.execute(statement).scalar_one_or_none()
    if project is None:
        raise HTTPException(status_code=404, detail="Project not found")
    return project


@app.get("/tags", response_model=list[str])
def get_tags(db: Session = Depends(get_db)):
    statement = (
        select(Tag.name)
        .where(Tag.projects.any(Project.is_published.is_(True)))
        .order_by(Tag.name)
    )
    return db.scalars(statement).all()


@app.get("/skills", response_model=list[str])
def get_skills(db: Session = Depends(get_db)):
    statement = (
        select(Skill.name)
        .where(Skill.projects.any(Project.is_published.is_(True)))
        .order_by(Skill.name)
    )
    return db.scalars(statement).all()


@app.get("/technologies", response_model=list[str])
def get_technologies(db: Session = Depends(get_db)):
    statement = (
        select(Technology.name)
        .where(Technology.projects.any(Project.is_published.is_(True)))
        .order_by(Technology.name)
    )
    return db.scalars(statement).all()


@app.get("/collections", response_model=list[CollectionResponse])
def get_collections(db: Session = Depends(get_db)):
    statement = (
        select(Collection)
        .where(
            Collection.is_published.is_(True),
            Collection.project_assignments.any(
                ProjectCollection.project.has(Project.is_published.is_(True))
            ),
        )
        .order_by(Collection.position, Collection.id)
    )

    return db.scalars(statement).all()
