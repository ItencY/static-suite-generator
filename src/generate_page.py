from pathlib import Path

from markdown_to_html import markdown_to_html_node


def extract_title(markdown: str) -> str:
    for line in markdown.splitlines():
        if line.startswith("# "):
            title = line[2:].strip()
            if title:
                return title

    raise ValueError("Markdown document does not contain an h1 heading")


def generate_page(
    from_path: str | Path,
    template_path: str | Path,
    dest_path: str | Path,
    basepath: str = "/",
) -> None:
    print(f"Generating page from {from_path} to {dest_path} using {template_path}")
    markdown = Path(from_path).read_text(encoding="utf-8")
    template = Path(template_path).read_text(encoding="utf-8")
    html_content = markdown_to_html_node(markdown).to_html()
    title = extract_title(markdown)
    full_html = template.replace("{{ Title }}", title).replace(
        "{{ Content }}", html_content
    )
    full_html = full_html.replace('href="/', f'href="{basepath}').replace(
        'src="/', f'src="{basepath}'
    )

    destination = Path(dest_path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(full_html, encoding="utf-8")


def generate_pages_recursive(
    dir_path_content: str | Path,
    template_path: str | Path,
    dest_dir_path: str | Path,
    basepath: str = "/",
) -> None:
    content_directory = Path(dir_path_content)
    destination_directory = Path(dest_dir_path)

    for source_path in content_directory.rglob("*.md"):
        if not source_path.is_file():
            continue
        relative_path = source_path.relative_to(content_directory).with_suffix(".html")
        generate_page(
            source_path,
            template_path,
            destination_directory / relative_path,
            basepath,
        )
