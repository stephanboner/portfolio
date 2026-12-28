from pathlib import Path

from .loader import load_portfolio
from .images import process_image


def main() -> None:
    content_directory = Path("../examples/content")

    portfolio = load_portfolio(content_directory)

    print("Portfolio Content Pipeline")
    print()

    print(f"Validated {len(portfolio.projects)} projects")

    for project in portfolio.projects:
        print(f"  {project.name} " f"({len(project.images)} images)")
        project_directory = content_directory / "projects" / project.slug

        for image in project.images:
            processed = process_image(project_directory, image.file)

            print(
                f"    {processed.blob_path} | "
                f"    {processed.width}x{processed.height} | "
                f"    {len(processed.data) / 1024:.1f} KB"
            )

    print()

    print(f"Validated {len(portfolio.collections)} collections")

    for collection in portfolio.collections:
        print(f"  {collection.name} " f"({len(collection.projects)} projects)")


if __name__ == "__main__":
    main()
