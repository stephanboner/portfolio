from pathlib import Path

import yaml

from .schemas import (
    ProjectContent,
    CollectionContent,
    CollectionsFile,
    PortfolioContent,
)


def load_project(path: Path) -> ProjectContent:
    file_content = yaml.safe_load(path.read_text(encoding="utf-8"))
    project = ProjectContent.model_validate(file_content)
    return project


def load_projects(directory: Path) -> list[ProjectContent]:
    files = sorted(directory.glob("*/project.yaml"))
    return [load_project(f) for f in files]


def load_collections(path: Path) -> list[CollectionContent]:
    file_content = yaml.safe_load(path.read_text(encoding="utf-8"))
    collections_content = CollectionsFile.model_validate(file_content)
    return collections_content.collections


def load_portfolio(directory: Path) -> PortfolioContent:
    projects = load_projects(directory / "projects")
    collections = load_collections(directory / "collections.yaml")
    return PortfolioContent(projects=projects, collections=collections)
