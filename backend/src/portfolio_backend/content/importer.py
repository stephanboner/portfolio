"""Synchronise validated YAML content with the portfolio database.

Use run_import for the CLI. import_portfolio joins a caller-owned transaction.
Missing projects and collections are reported and retained. Azure uploads are
handled separately by storage.publish_images.
"""

from collections import Counter
from dataclasses import dataclass, field

from sqlalchemy import Engine, func, select
from sqlalchemy.orm import Session, selectinload

from ..models import (
    Collection,
    Project,
    ProjectCollection,
    ProjectImage,
    ProjectLink,
    Skill,
    Tag,
    Technology,
)
from .schemas import CollectionContent, PortfolioContent, ProjectContent


@dataclass
class ImportResult:
    projects: Counter[str] = field(default_factory=Counter)
    collections: Counter[str] = field(default_factory=Counter)
    warnings: list[str] = field(default_factory=list)


def load_lookup[T: (Tag, Technology, Skill)](
    session: Session, model: type[T]
) -> dict[str, T]:
    return {item.name: item for item in session.scalars(select(model))}


def resolve_lookup[T: (Tag, Technology, Skill)](
    session: Session, model: type[T], names: list[str], existing: dict[str, T]
) -> list[T]:
    result = []
    for name in dict.fromkeys(names):
        if not name.strip():
            raise ValueError(f"Empty {model.__name__} name")
        if name not in existing:
            existing[name] = model(name=name)
            session.add(existing[name])
        result.append(existing[name])
    return result


def load_existing_projects(session: Session) -> dict[str, Project]:
    statement = select(Project).options(
        selectinload(Project.tags),
        selectinload(Project.technologies),
        selectinload(Project.skills),
        selectinload(Project.images),
        selectinload(Project.links),
    )
    return {project.slug: project for project in session.scalars(statement)}


def _sync_images(
    session: Session, project: Project, source: ProjectContent, paths: list[str]
) -> bool:
    # Drafts have no public uploads. Keep previous image rows until republished.
    if not source.is_published:
        return False
    existing = {image.position: image for image in project.images}
    changed = False
    for position, (image, path) in enumerate(zip(source.images, paths, strict=True), 1):
        row = existing.pop(position, None)
        if row is None:
            row = ProjectImage(position=position)
            project.images.append(row)
        elif (row.blob_path, row.title, row.alt_text) == (
            path,
            image.title,
            image.alt_text,
        ):
            continue
        row.blob_path = path
        row.title = image.title
        row.alt_text = image.alt_text
        changed = True
    # This relationship has no delete-orphan cascade.
    for row in existing.values():
        session.delete(row)
        changed = True
    return changed


def _sync_links(session: Session, project: Project, source: ProjectContent) -> bool:
    # Links have no position column, so ignore ordering.
    desired = [(str(link.url), link.description) for link in source.links]
    current = [(link.url, link.description) for link in project.links]
    if Counter(current) == Counter(desired):
        return False
    for link in project.links:
        session.delete(link)
    for url, description in desired:
        project.links.append(ProjectLink(url=url, description=description))
    return True


def _sync_projects(
    session: Session,
    portfolio: PortfolioContent,
    image_paths: dict[str, list[str]],
    result: ImportResult,
) -> dict[str, Project]:
    projects = load_existing_projects(session)
    tags = load_lookup(session, Tag)
    technologies = load_lookup(session, Technology)
    skills = load_lookup(session, Skill)
    missing = projects.keys() - {source.slug for source in portfolio.projects}
    for slug in sorted(missing):
        result.warnings.append(f"Project absent from YAML, retained: {slug}")

    for source in portfolio.projects:
        is_new = source.slug not in projects
        if is_new:
            projects[source.slug] = Project(slug=source.slug)
            session.add(projects[source.slug])
        project = projects[source.slug]
        project.name = source.name
        project.short_description = source.short_description
        project.description = source.description
        project.organisation = source.organisation
        project.role = source.role
        project.start_date = source.start_date
        project.end_date = source.end_date
        project.is_published = source.is_published

        project.tags = resolve_lookup(session, Tag, source.tags, tags)
        project.technologies = resolve_lookup(
            session, Technology, source.technologies, technologies
        )
        project.skills = resolve_lookup(session, Skill, source.skills, skills)
        images_changed = _sync_images(
            session, project, source, image_paths.get(source.slug, [])
        )
        links_changed = _sync_links(session, project, source)

        if is_new:
            result.projects["created"] += 1
        elif images_changed or links_changed or session.is_modified(project):
            # SQLAlchemy onupdate alone misses relationship-only changes.
            project.updated_at = func.now()
            result.projects["updated"] += 1
        else:
            result.projects["unchanged"] += 1

    session.flush()
    # Explicit deletes leave stale entries in loaded ORM collections until expiry.
    for source in portfolio.projects:
        session.expire(projects[source.slug], ["images", "links", "cover_image"])
    return projects


def _sync_collections(
    session: Session,
    sources: list[CollectionContent],
    projects: dict[str, Project],
    result: ImportResult,
) -> None:
    statement = select(Collection).options(selectinload(Collection.project_assignments))
    existing = {row.slug: row for row in session.scalars(statement)}
    requested = {source.slug for source in sources}
    for slug in sorted(existing.keys() - requested):
        result.warnings.append(f"Collection absent from YAML, retained: {slug}")

    # Release the single default before assigning a new one or unpublishing it.
    default_slug = next((source.slug for source in sources if source.is_default), None)
    previous = next((row for row in existing.values() if row.is_default), None)
    released_slug = None
    if previous and previous.slug != default_slug:
        if previous.slug in requested or default_slug is not None:
            released_slug = previous.slug
            previous.is_default = False
            session.flush()
            if released_slug not in requested:
                result.warnings.append(f"Previous default cleared: {released_slug}")
                result.collections["updated"] += 1

    for position, source in enumerate(sources, 1):
        row = existing.get(source.slug)
        is_new = row is None
        if row is None:
            row = Collection(slug=source.slug)
            session.add(row)
        row.name = source.name
        row.position = position
        row.is_default = source.is_default
        row.is_published = source.is_published

        desired = [
            (projects[slug].id, index) for index, slug in enumerate(source.projects, 1)
        ]
        current = [(item.project_id, item.position) for item in row.project_assignments]
        changed = (
            current != desired
            or source.slug == released_slug
            or session.is_modified(row)
        )
        if current != desired:
            # Flush orphan deletes first to avoid duplicate PKs and positions.
            if current:
                row.project_assignments.clear()
                session.flush()
            row.project_assignments.extend(
                ProjectCollection(project_id=project_id, position=index)
                for project_id, index in desired
            )
        status = "created" if is_new else "updated" if changed else "unchanged"
        result.collections[status] += 1
    session.flush()


def import_portfolio(
    session: Session,
    portfolio: PortfolioContent,
    image_paths: dict[str, list[str]],
) -> ImportResult:
    """Flush the import. The caller owns commit and rollback."""
    for project in portfolio.projects:
        if not project.is_published:
            continue
        paths = image_paths.get(project.slug, [])
        if len(paths) != len(project.images) or any(not path.strip() for path in paths):
            raise ValueError(f"Missing or inconsistent image paths for {project.slug}")

    result = ImportResult()
    with session.no_autoflush:
        projects = _sync_projects(session, portfolio, image_paths, result)
        _sync_collections(session, portfolio.collections, projects, result)
    return result


def run_import(
    engine: Engine,
    portfolio: PortfolioContent,
    image_paths: dict[str, list[str]],
    *,
    dry_run: bool = True,
) -> ImportResult:
    """Use a fresh transaction. A dry run can still advance database sequences."""
    with Session(engine) as session:
        with session.begin():
            result = import_portfolio(session, portfolio, image_paths)
            if dry_run:
                session.rollback()
        return result
