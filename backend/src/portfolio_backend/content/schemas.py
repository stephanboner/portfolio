from datetime import date

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    HttpUrl,
    model_validator,
)

from typing import Annotated, Self

Slug = Annotated[
    str,
    Field(
        min_length=1,
        max_length=100,
        pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$",
    ),
]


class ContentModel(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )


class ImageContent(ContentModel):
    file: str = Field(min_length=1)
    title: str | None = None
    alt_text: str | None = None


class LinkContent(ContentModel):
    url: HttpUrl
    description: str = Field(min_length=1)


class ProjectContent(ContentModel):
    slug: Slug
    name: str = Field(min_length=1)
    short_description: str | None = Field(max_length=200)
    description: str = Field(min_length=1)
    organisation: str | None = None
    role: str | None = None
    start_date: date = Field()
    end_date: date | None = None
    is_published: bool = Field()
    tags: list[str] = Field(default_factory=list)
    technologies: list[str] = Field(default_factory=list)
    skills: list[str] = Field(default_factory=list)
    images: list[ImageContent] = Field(default_factory=list, max_length=5)
    links: list[LinkContent] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_dates(self) -> Self:
        if self.end_date is not None and self.end_date < self.start_date:
            raise ValueError("End date must not precede start date")
        return self


class CollectionContent(ContentModel):
    slug: Slug
    name: str = Field(min_length=1)
    is_default: bool = False
    is_published: bool = False
    projects: list[Slug] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_default_published(self) -> Self:
        if self.is_default and not self.is_published:
            raise ValueError("The default collection must be published")
        return self

    @model_validator(mode="after")
    def validate_doubled_projects(self) -> Self:
        if len(self.projects) != len(set(self.projects)):
            raise ValueError("Duplicate projects in collection")
        return self


class PortfolioContent(ContentModel):
    projects: list[ProjectContent]
    collections: list[CollectionContent]

    @model_validator(mode="after")
    def validate_unique_project_slugs(self) -> Self:
        slugs = [p.slug for p in self.projects]
        if len(slugs) != len(set(slugs)):
            raise ValueError("Project slug used twice")
        return self

    @model_validator(mode="after")
    def validate_unique_collection_slugs(self) -> Self:
        slugs = [p.slug for p in self.collections]
        if len(slugs) != len(set(slugs)):
            raise ValueError("Collection slug used twice")
        return self

    @model_validator(mode="after")
    def validate_max_one_default_collection(self) -> Self:
        default = None
        for c in self.collections:
            if c.is_default:
                if default is not None:
                    raise ValueError(
                        f"At least two default collections: {c.slug} and {default.slug}"
                    )
                else:
                    default = c
        return self

    @model_validator(mode="after")
    def validate_collection_contains_invalid_project(self) -> Self:
        project_slugs = [p.slug for p in self.projects]
        for c in self.collections:
            for p in c.projects:
                if p not in project_slugs:
                    raise ValueError(
                        f"Inexisting project {p.slug} mentioned in collection {c.slug}"
                    )
        return self

    @model_validator(mode="after")
    def validate_collection_not_named_all(self) -> Self:
        for c in self.collections:
            if c.slug == "all":
                raise ValueError('Collections must not use the slug "all"')
        return self


class CollectionsFile(ContentModel):
    collections: list[CollectionContent]
