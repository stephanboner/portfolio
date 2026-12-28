from pathlib import Path

from .loader import load_portfolio


def main() -> None:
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


if __name__ == "__main__":
    main()
