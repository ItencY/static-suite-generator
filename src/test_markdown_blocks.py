import unittest

from markdown_blocks import markdown_to_blocks


class TestMarkdownToBlocks(unittest.TestCase):
    def test_markdown_to_blocks(self):
        markdown = """
This is **bolded** paragraph

This is another paragraph with _italic_ text and `code` here
This is the same paragraph on a new line

- This is a list
- with items
"""

        self.assertEqual(
            markdown_to_blocks(markdown),
            [
                "This is **bolded** paragraph",
                "This is another paragraph with _italic_ text and `code` here\n"
                "This is the same paragraph on a new line",
                "- This is a list\n- with items",
            ],
        )

    def test_removes_empty_blocks_from_extra_newlines(self):
        markdown = "\n\nFirst block\n\n\n\nSecond block\n\n"

        self.assertEqual(
            markdown_to_blocks(markdown),
            ["First block", "Second block"],
        )

    def test_strips_block_whitespace(self):
        markdown = " \tFirst block \t\n\n  Second block  "

        self.assertEqual(
            markdown_to_blocks(markdown),
            ["First block", "Second block"],
        )

    def test_empty_markdown_returns_no_blocks(self):
        self.assertEqual(markdown_to_blocks(" \n\n \t "), [])


if __name__ == "__main__":
    unittest.main()
