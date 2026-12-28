"""Publish versioned WebP images from validated portfolio content."""

from pathlib import Path
from typing import TYPE_CHECKING

from azure.core.exceptions import ResourceExistsError
from azure.identity import AzureCliCredential
from azure.storage.blob import ContainerClient, ContentSettings

from .images import ProcessedImage, process_image

if TYPE_CHECKING:
    from .schemas import PortfolioContent


def _upload_image(container: ContainerClient, image: ProcessedImage) -> str:
    blob = container.get_blob_client(image.blob_path)
    if blob.exists():
        return "unchanged"

    try:
        blob.upload_blob(
            image.data,
            overwrite=False,
            content_settings=ContentSettings(
                content_type="image/webp",
                cache_control="public, max-age=31536000, immutable",
            ),
        )
    except ResourceExistsError:
        # Another importer created the same blob after our existence check.
        return "unchanged"
    return "uploaded"


def publish_images(
    portfolio: "PortfolioContent",
    content_directory: Path,
    *,
    account_url: str,
    container_name: str,
    dry_run: bool = True,
) -> dict[str, list[str]]:
    """Return ordered blob paths by published project slug. Dry runs are offline."""
    prepared_images: list[ProcessedImage] = []
    paths_by_project: dict[str, list[str]] = {}

    # Finish all local image processing before the first remote write.
    for project in portfolio.projects:
        if not project.is_published:
            continue

        project_directory = content_directory / "projects" / project.slug
        paths_by_project[project.slug] = []
        for source in project.images:
            image = process_image(project_directory, source.file)
            paths_by_project[project.slug].append(image.blob_path)
            prepared_images.append(image)

    if dry_run or not prepared_images:
        for image in prepared_images:
            print(f"[planned] {image.blob_path} ({len(image.data):,} bytes)")
        return paths_by_project

    with AzureCliCredential() as credential:
        with ContainerClient(
            account_url=account_url,
            container_name=container_name,
            credential=credential,
        ) as container:
            for image in prepared_images:
                status = _upload_image(container, image)
                print(f"[{status}] {image.blob_path}")

    return paths_by_project
