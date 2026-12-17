import tempfile
import unittest
from pathlib import Path

from main import copy_static_to_public


class TestCopyStaticToPublic(unittest.TestCase):
    def test_copies_nested_files_and_clears_destination(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            source = root / "static"
            destination = root / "public"
            nested_directory = source / "images" / "nested"
            nested_directory.mkdir(parents=True)
            (source / "index.css").write_text("body {}")
            (nested_directory / "image.png").write_bytes(b"image data")
            destination.mkdir()
            (destination / "stale.txt").write_text("remove me")

            copy_static_to_public(source, destination)

            self.assertEqual((destination / "index.css").read_text(), "body {}")
            self.assertEqual(
                (destination / "images" / "nested" / "image.png").read_bytes(),
                b"image data",
            )
            self.assertFalse((destination / "stale.txt").exists())

    def test_missing_source_raises_without_clearing_destination(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            destination = root / "public"
            destination.mkdir()
            preserved_file = destination / "existing.txt"
            preserved_file.write_text("preserve")

            with self.assertRaises(FileNotFoundError):
                copy_static_to_public(root / "missing", destination)

            self.assertEqual(preserved_file.read_text(), "preserve")

    def test_overlapping_source_and_destination_are_rejected(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            source = root / "static"
            source.mkdir()

            with self.assertRaises(ValueError):
                copy_static_to_public(source, source / "public")


if __name__ == "__main__":
    unittest.main()
