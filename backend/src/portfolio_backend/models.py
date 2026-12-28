from sqlalchemy import (
    Text,
    Boolean,
    Date,
    DateTime,
    Table,
    Column,
    Integer,
    ForeignKey,
    Identity,
    CheckConstraint,
    UniqueConstraint,
    text,
    func,
    Index,
    String,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from datetime import date, datetime

from .database import Base

# ==========================================
# Association Tables
# ==========================================

project_tags = Table(
    "project_tags",
    Base.metadata,
    Column(
        "tag_id", Integer, ForeignKey("tags.id", ondelete="CASCADE"), primary_key=True
    ),
    Column(
        "project_id",
        Integer,
        ForeignKey("projects.id", ondelete="CASCADE"),
        primary_key=True,
    ),
)

project_technologies = Table(
    "project_technologies",
    Base.metadata,
    Column(
        "technology_id",
        Integer,
        ForeignKey("technologies.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    Column(
        "project_id",
        Integer,
        ForeignKey("projects.id", ondelete="CASCADE"),
        primary_key=True,
    ),
)

project_skills = Table(
    "project_skills",
    Base.metadata,
    Column(
        "skill_id",
        Integer,
        ForeignKey("skills.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    Column(
        "project_id",
        Integer,
        ForeignKey("projects.id", ondelete="CASCADE"),
        primary_key=True,
    ),
)

# ==========================================
# ORM Models
# ==========================================


class Project(Base):
    __tablename__ = "projects"

    __table_args__ = (
        CheckConstraint("end_date >= start_date", name="ck_end_date_not_before_start"),
        CheckConstraint(
            "LENGTH(short_description) <= 200",
            name="ck_projects_short_description_length",
        ),
        UniqueConstraint("slug", name="uq_project_slug"),
    )

    # Attributes
    id: Mapped[int] = mapped_column(Identity(always=True), primary_key=True)
    slug: Mapped[str] = mapped_column(String(100), nullable=False)
    name: Mapped[str] = mapped_column(Text, nullable=False)
    short_description: Mapped[str | None] = mapped_column(Text, nullable=True)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    start_date: Mapped[date] = mapped_column(Date, nullable=False)
    end_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    is_published: Mapped[bool] = mapped_column(
        Boolean, nullable=False, server_default=text("false")
    )
    organisation: Mapped[str | None] = mapped_column(Text, nullable=True)
    role: Mapped[str | None] = mapped_column(Text, nullable=True)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )

    # Relationships
    images: Mapped[list["ProjectImage"]] = relationship(
        back_populates="project", order_by="ProjectImage.position"
    )
    links: Mapped[list["ProjectLink"]] = relationship(back_populates="project")
    tags: Mapped[list["Tag"]] = relationship(
        secondary=project_tags, back_populates="projects"
    )
    technologies: Mapped[list["Technology"]] = relationship(
        secondary=project_technologies, back_populates="projects"
    )
    skills: Mapped[list["Skill"]] = relationship(
        secondary=project_skills, back_populates="projects"
    )
    cover_image: Mapped["ProjectImage | None"] = relationship(
        primaryjoin="and_(Project.id == ProjectImage.project_id, ProjectImage.position == 1)",
        uselist=False,
        viewonly=True,
    )
    collection_assignments: Mapped[list["ProjectCollection"]] = relationship(
        back_populates="project",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

    # Representation
    def __repr__(self) -> str:
        return f"Project(id={self.id}, name={self.name!r}, start_date={self.start_date!r}, end_date={self.end_date!r})"


class ProjectImage(Base):
    __tablename__ = "project_images"

    __table_args__ = (
        UniqueConstraint("project_id", "position", name="uq_image_position_per_project"),
        CheckConstraint("position BETWEEN 1 AND 5", name="ck_image_position_1_to_5"),
    )

    # Attributes
    id: Mapped[int] = mapped_column(Identity(always=True), primary_key=True)
    blob_path: Mapped[str] = mapped_column(Text, nullable=False)
    title: Mapped[str | None] = mapped_column(Text, nullable=True)
    alt_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    project_id: Mapped[int] = mapped_column(
        ForeignKey("projects.id", ondelete="CASCADE")
    )
    position: Mapped[int] = mapped_column(Integer, nullable=False)

    # Relationships
    project: Mapped["Project"] = relationship(back_populates="images")

    # Representation
    def __repr__(self) -> str:
        return f"ProjectImage(id={self.id}, title={self.title}, blob_path={self.blob_path})"


class ProjectLink(Base):
    __tablename__ = "project_links"

    # Attributes
    id: Mapped[int] = mapped_column(Identity(always=True), primary_key=True)
    url: Mapped[str] = mapped_column(Text, nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    project_id: Mapped[int] = mapped_column(
        ForeignKey("projects.id", ondelete="CASCADE")
    )

    # Relationships
    project: Mapped["Project"] = relationship(back_populates="links")

    # Representation
    def __repr__(self) -> str:
        return (
            f"ProjectLink(id={self.id}, url={self.url}, description={self.description})"
        )


class Tag(Base):
    __tablename__ = "tags"

    # Attributes
    id: Mapped[int] = mapped_column(Identity(always=True), primary_key=True)
    name: Mapped[str] = mapped_column(Text, unique=True)

    # Relationships
    projects: Mapped[list["Project"]] = relationship(
        secondary=project_tags, back_populates="tags"
    )

    # Representation
    def __repr__(self) -> str:
        return f"Tag(id={self.id}, name={self.name!r})"


class Technology(Base):
    __tablename__ = "technologies"

    # Attributes
    id: Mapped[int] = mapped_column(Identity(always=True), primary_key=True)
    name: Mapped[str] = mapped_column(Text, nullable=False, unique=True)

    # Relationships
    projects: Mapped[list["Project"]] = relationship(
        secondary=project_technologies, back_populates="technologies"
    )

    # Representation
    def __repr__(self) -> str:
        return f"Technology(id={self.id}, name={self.name!r})"


class Skill(Base):
    __tablename__ = "skills"

    # Attributes
    id: Mapped[int] = mapped_column(Identity(always=True), primary_key=True)
    name: Mapped[str] = mapped_column(Text, nullable=False, unique=True)

    # Relationships
    projects: Mapped[list["Project"]] = relationship(
        secondary=project_skills, back_populates="skills"
    )

    # Representation
    def __repr__(self) -> str:
        return f"Skill(id={self.id}, name={self.name!r})"


class Collection(Base):
    __tablename__ = "collections"
    __table_args__ = (
        CheckConstraint("position > 0", name="ck_collections_position_positive"),
        CheckConstraint(
            "NOT is_default OR is_published",
            name="ck_collections_default_must_be_published",
        ),
        Index(
            "uq_collections_default",
            "is_default",
            unique=True,
            postgresql_where=text("is_default IS TRUE"),
        ),
    )

    id: Mapped[int] = mapped_column(Identity(always=True), primary_key=True)
    slug: Mapped[str] = mapped_column(Text, nullable=False, unique=True)
    name: Mapped[str] = mapped_column(Text, nullable=False)
    position: Mapped[int] = mapped_column(Integer, nullable=False)
    is_published: Mapped[bool] = mapped_column(
        Boolean, nullable=False, server_default=text("false")
    )
    is_default: Mapped[bool] = mapped_column(
        Boolean, nullable=False, server_default=text("false")
    )

    project_assignments: Mapped[list["ProjectCollection"]] = relationship(
        back_populates="collection",
        cascade="all, delete-orphan",
        passive_deletes=True,
        order_by="ProjectCollection.position",
    )


class ProjectCollection(Base):
    __tablename__ = "project_collections"

    __table_args__ = (
        UniqueConstraint(
            "collection_id",
            "position",
            name="uq_collection_position",
            deferrable=True,
            initially="IMMEDIATE",
        ),
        CheckConstraint(
            "position > 0", name="ck_project_collections_position_positive"
        ),
    )

    project_id: Mapped[int] = mapped_column(
        ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, primary_key=True
    )
    collection_id: Mapped[int] = mapped_column(
        ForeignKey("collections.id", ondelete="CASCADE"),
        nullable=False,
        primary_key=True,
    )
    position: Mapped[int] = mapped_column(Integer, nullable=False)

    project: Mapped["Project"] = relationship(back_populates="collection_assignments")
    collection: Mapped["Collection"] = relationship(
        back_populates="project_assignments"
    )
