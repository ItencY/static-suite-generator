import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from main import copy_static_to_docs, main


class TestCopyStaticToDocs(unittest.TestCase):
    def test_copies_nested_files_and_clears_destination(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            source = root / "static"
            destination = root / "docs"
            nested_directory = source / "images" / "nested"
            nested_directory.mkdir(parents=True)
            (source / "index.css").write_text("body {}")
            (nested_directory / "image.png").write_bytes(b"image data")
            destination.mkdir()
            (destination / "stale.txt").write_text("remove me")

            copy_static_to_docs(source, destination)

            self.assertEqual((destination / "index.css").read_text(), "body {}")
            self.assertEqual(
                (destination / "images" / "nested" / "image.png").read_bytes(),
                b"image data",
            )
            self.assertFalse((destination / "stale.txt").exists())

    def test_missing_source_raises_without_clearing_destination(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            destination = root / "docs"
            destination.mkdir()
            preserved_file = destination / "existing.txt"
            preserved_file.write_text("preserve")

            with self.assertRaises(FileNotFoundError):
                copy_static_to_docs(root / "missing", destination)

            self.assertEqual(preserved_file.read_text(), "preserve")

    def test_overlapping_source_and_destination_are_rejected(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            source = root / "static"
            source.mkdir()

            with self.assertRaises(ValueError):
                copy_static_to_docs(source, source / "docs")


class TestMain(unittest.TestCase):
    def test_passes_cli_basepath_or_defaults_to_root(self):
        with (
            patch("main.copy_static_to_docs"),
            patch("main.generate_pages_recursive") as generate_pages,
        ):
            for arguments, expected_basepath in (
                (["main.py"], "/"),
                (["main.py", "/repo/"], "/repo/"),
            ):
                with patch("main.sys.argv", arguments):
                    main()

                self.assertEqual(generate_pages.call_args.args[3], expected_basepath)


if __name__ == "__main__":
    unittest.main()
