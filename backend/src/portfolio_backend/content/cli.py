from pathlib import Path
import argparse
import os

from .loader import load_portfolio
from .images import process_image
from .storage import publish_images


def main() -> None:
    parser = argparse.ArgumentParser(description="Portfolio Content Pipeline")
    parser.add_argument(
        "--upload-images",
        action="store_true",
        help="Upload published project images to Azure Blob Storage",
    )
    args = parser.parse_args()

    content_directory = Path("../examples/content")

    portfolio = load_portfolio(content_directory)

    print("Portfolio Content Pipeline")
    print()

    print(f"Validated {len(portfolio.projects)} projects")

    for project in portfolio.projects:
        print(f"  {project.name} " f"({len(project.images)} images)")

    print()

    print(f"Validated {len(portfolio.collections)} collections")

    for collection in portfolio.collections:
        print(f"  {collection.name} " f"({len(collection.projects)} projects)")

    image_paths = publish_images(
        portfolio,
        content_directory,
        account_url=os.environ["AZURE_STORAGE_ACCOUNT_URL"],
        container_name=os.environ["AZURE_STORAGE_CONTAINER"],
        dry_run=not args.upload_images,
    )

    print()
    print(f"Processed images for {len(image_paths)} published projects")


if __name__ == "__main__":
    main()
