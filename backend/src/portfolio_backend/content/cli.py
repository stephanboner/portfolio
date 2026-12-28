"""Validate portfolio content, preview the database import or publish it."""

from pathlib import Path
import argparse
import os
import sys

from yaml import YAMLError

from .loader import load_portfolio
from .images import process_image
from .schemas import PortfolioContent


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument(
        "--content-dir",
        type=Path,
        default=Path("../examples/content"),
        help="Directory containing collections.yaml and projects/ (relative to cwd).",
    )
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--validate", action="store_true", help="Check YAML and images offline."
    )
    mode.add_argument(
        "--preview", action="store_true", help="Roll back database changes (default)."
    )
    mode.add_argument(
        "--apply", action="store_true", help="Upload images and commit the import."
    )
    return parser.parse_args()


def required_setting(name: str) -> str:
    value = os.environ.get(name, "").strip()
    if not value:
        raise ValueError(f"Missing environment variable: {name}")
    return value


def validate_images(portfolio: PortfolioContent, directory: Path) -> None:
    """Check all referenced images, including drafts, without uploading anything."""
    for project in portfolio.projects:
        for image in project.images:
            processed = process_image(directory / "projects" / project.slug, image.file)
            print(f"[valid] {processed.blob_path} ({len(processed.data):,} bytes)")


def run_pipeline(args: argparse.Namespace) -> None:
    directory = args.content_dir.expanduser().resolve()
    print("Portfolio Content Pipeline")
    print(f"Content directory: {directory}")
    if not (directory / "projects").is_dir():
        raise ValueError(f"Missing projects directory: {directory / 'projects'}")

    portfolio = load_portfolio(directory)
    if not portfolio.projects:
        raise ValueError("No projects found. Expected projects/<slug>/project.yaml.")

    print(f"Validated {len(portfolio.projects)} projects")
    for project in portfolio.projects:
        status = "published" if project.is_published else "draft"
        print(f"  {project.name} ({len(project.images)} images, {status})")
    print(f"Validated {len(portfolio.collections)} collections")
    for collection in portfolio.collections:
        print(f"  {collection.name} ({len(collection.projects)} projects)")

    if args.validate:
        validate_images(portfolio, directory)
        print("Validation completed. No database or Azure access.")
        return

    # Importing database also loads the PostgreSQL settings.
    from ..database import engine
    from .importer import run_import
    from .storage import publish_images

    dry_run = not args.apply
    print("Mode: preview" if dry_run else "Mode: apply")
    print(f"Database: {engine.url.host}/{engine.url.database}")

    account_url = ""
    container_name = ""
    if args.apply and any(p.is_published and p.images for p in portfolio.projects):
        account_url = required_setting("AZURE_STORAGE_ACCOUNT_URL")
        container_name = required_setting("AZURE_STORAGE_CONTAINER")

    image_paths = publish_images(
        portfolio,
        directory,
        account_url=account_url,
        container_name=container_name,
        dry_run=dry_run,
    )
    print(f"Processed images for {len(image_paths)} published projects")

    result = run_import(engine, portfolio, image_paths, dry_run=dry_run)
    if dry_run:
        print("Preview completed. No uploads. Database changes rolled back.")
    else:
        print("Import completed.")

    for label, counts in (
        ("Projects", result.projects),
        ("Collections", result.collections),
    ):
        print(label)
        print(f"  Created:   {counts['created']}")
        print(f"  Updated:   {counts['updated']}")
        print(f"  Unchanged: {counts['unchanged']}")

    for warning in result.warnings:
        print(f"Warning: {warning}")


def main() -> None:
    args = parse_args()
    try:
        run_pipeline(args)
    except (OSError, ValueError, YAMLError) as error:
        print(f"Content pipeline failed: {error}", file=sys.stderr)
        raise SystemExit(1) from None


if __name__ == "__main__":
    main()
