from pathlib import Path
import argparse
import os

from .loader import load_portfolio
from .images import process_image
from .storage import publish_images
from ..database import engine
from .importer import run_import


def main() -> None:
    parser = argparse.ArgumentParser(description="Portfolio Content Pipeline")
    parser.add_argument(
        "--apply",
        action="store_true",
        help="Upload images and commit changes to the database",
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

    dry_run = not args.apply

    image_paths = publish_images(
        portfolio,
        content_directory,
        account_url=os.environ["AZURE_STORAGE_ACCOUNT_URL"],
        container_name=os.environ["AZURE_STORAGE_CONTAINER"],
        dry_run=dry_run,
    )

    print()
    print(f"Processed images for {len(image_paths)} published projects")

    result = run_import(
        engine,
        portfolio,
        image_paths,
        dry_run=dry_run,
    )

    print()

    print("Dry run" if dry_run else "Import completed")

    for label, counts in [
        ("Projects", result.projects),
        ("Collections", result.collections),
    ]:
        print()
        print(label)
        print(f"  Created:   {counts['created']}")
        print(f"  Updated:   {counts['updated']}")
        print(f"  Unchanged: {counts['unchanged']}")

    for warning in result.warnings:
        print(f"Warning: {warning}")


if __name__ == "__main__":
    main()
