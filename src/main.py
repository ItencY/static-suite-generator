from pathlib import Path
import shutil

from generate_page import generate_page


def copy_files_recursive(source: Path, destination: Path) -> None:
    if source.is_dir():
        destination.mkdir(parents=True, exist_ok=True)
        for source_item in source.iterdir():
            copy_files_recursive(source_item, destination / source_item.name)
        return

    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy(source, destination)
    print(f"Copied {source} to {destination}")


def copy_static_to_public(source: Path, destination: Path) -> None:
    if not source.is_dir():
        raise FileNotFoundError(f"Static source directory does not exist: {source}")

    source_path = source.resolve()
    destination_path = destination.resolve()
    if (
        source_path == destination_path
        or source_path in destination_path.parents
        or destination_path in source_path.parents
    ):
        raise ValueError("Source and destination directories must not overlap")

    if destination.exists():
        if destination.is_dir():
            shutil.rmtree(destination)
        else:
            destination.unlink()

    copy_files_recursive(source, destination)


def main() -> None:
    project_root = Path(__file__).resolve().parent.parent
    copy_static_to_public(project_root / "static", project_root / "public")
    generate_page(
        project_root / "content" / "index.md",
        project_root / "template.html",
        project_root / "public" / "index.html",
    )


if __name__ == "__main__":
    main()
