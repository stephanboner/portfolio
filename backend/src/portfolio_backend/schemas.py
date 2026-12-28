from pydantic import BaseModel, ConfigDict, field_validator
from datetime import date

class ORMResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

class ImageResponse(ORMResponse):
    blob_path: str
    title: str | None
    alt_text: str | None
    position: int


class LinkResponse(ORMResponse):
    url: str
    description: str


class ProjectSummary(ORMResponse):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    short_description: str | None
    description: str
    start_date: date
    end_date: date | None
    organisation: str | None
    role: str | None
    tags: list[str]
    technologies: list[str]
    skills: list[str]
    cover_image: ImageResponse | None

    @field_validator("tags", "technologies", "skills", mode="before")
    @classmethod
    def extract_names(cls, value):
        return [
            item if isinstance(item, str) else item.name
            for item in value
        ]

    
class ProjectDetail(ProjectSummary):
    images: list[ImageResponse]
    links: list[LinkResponse]
    
    
class CollectionResponse(ORMResponse):
    slug: str
    name: str
    is_default: bool