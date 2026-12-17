import tempfile
import unittest
from pathlib import Path

from generate_page import extract_title, generate_page, generate_pages_recursive


class TestExtractTitle(unittest.TestCase):
    def test_extracts_h1_title(self):
        self.assertEqual(extract_title("# Hello"), "Hello")

    def test_strips_title_whitespace(self):
        self.assertEqual(extract_title("#  Hello world  "), "Hello world")

    def test_skips_other_heading_levels(self):
        markdown = "## Not the title\n\n# Actual title\n"

        self.assertEqual(extract_title(markdown), "Actual title")

    def test_raises_when_h1_is_missing(self):
        with self.assertRaisesRegex(ValueError, "h1 heading"):
            extract_title("## Only an h2 heading")

    def test_raises_when_h1_has_no_title(self):
        with self.assertRaises(ValueError):
            extract_title("# ")


class TestGeneratePage(unittest.TestCase):
    def test_replaces_template_values_and_creates_parent_directories(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            markdown_path = root / "index.md"
            template_path = root / "template.html"
            destination_path = root / "generated" / "nested" / "index.html"
            markdown_path.write_text("# Hello\n\nA **bold** paragraph.", encoding="utf-8")
            template_path.write_text(
                "<title>{{ Title }}</title><main>{{ Content }}</main>",
                encoding="utf-8",
            )

            generate_page(markdown_path, template_path, destination_path)

            self.assertEqual(
                destination_path.read_text(encoding="utf-8"),
                "<title>Hello</title><main><div><h1>Hello</h1>"
                "<p>A <b>bold</b> paragraph.</p></div></main>",
            )

    def test_replaces_root_relative_asset_and_link_paths(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            markdown_path = root / "index.md"
            template_path = root / "template.html"
            destination_path = root / "index.html"
            markdown_path.write_text("# Hello", encoding="utf-8")
            template_path.write_text(
                '<a href="/blog">Blog</a><img src="/images/photo.png">'
                "{{ Content }}",
                encoding="utf-8",
            )

            generate_page(markdown_path, template_path, destination_path, "/repo/")

            generated_html = destination_path.read_text(encoding="utf-8")
            self.assertIn('href="/repo/blog"', generated_html)
            self.assertIn('src="/repo/images/photo.png"', generated_html)


class TestGeneratePagesRecursive(unittest.TestCase):
    def test_generates_markdown_pages_in_matching_directory_structure(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            content_directory = root / "content"
            template_path = root / "template.html"
            destination_directory = root / "docs"
            (content_directory / "blog" / "post").mkdir(parents=True)
            (content_directory / "index.md").write_text("# Home", encoding="utf-8")
            (content_directory / "blog" / "post" / "index.md").write_text(
                "# Blog post", encoding="utf-8"
            )
            (content_directory / "notes.txt").write_text("Not a page", encoding="utf-8")
            template_path.write_text(
                '<title>{{ Title }}</title><link href="/index.css">'
                "{{ Content }}",
                encoding="utf-8",
            )

            generate_pages_recursive(
                content_directory, template_path, destination_directory, "/repo/"
            )

            home_page = destination_directory / "index.html"
            home_html = home_page.read_text(encoding="utf-8")
            self.assertIn("<title>Home</title>", home_html)
            self.assertIn('href="/repo/index.css"', home_html)
            nested_page = destination_directory / "blog" / "post" / "index.html"
            self.assertIn(
                "<title>Blog post</title>", nested_page.read_text(encoding="utf-8")
            )
            self.assertFalse((destination_directory / "notes.html").exists())


if __name__ == "__main__":
    unittest.main()
