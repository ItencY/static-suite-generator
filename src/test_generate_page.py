import tempfile
import unittest
from pathlib import Path

from generate_page import extract_title, generate_page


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


if __name__ == "__main__":
    unittest.main()
