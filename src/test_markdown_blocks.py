import unittest

from markdown_blocks import BlockType, block_to_block_type, markdown_to_blocks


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


class TestBlockToBlockType(unittest.TestCase):
    def test_headings_with_one_to_six_hashes(self):
        for hash_count in range(1, 7):
            with self.subTest(hash_count=hash_count):
                self.assertEqual(
                    block_to_block_type(f"{'#' * hash_count} Heading"),
                    BlockType.HEADING,
                )

    def test_invalid_heading_syntax_is_paragraph(self):
        for block in ("Heading", "#Heading", "####### Heading", "# "):
            with self.subTest(block=block):
                self.assertEqual(
                    block_to_block_type(block),
                    BlockType.PARAGRAPH,
                )

    def test_multiline_fenced_code_block(self):
        block = "```\nprint('hello')\n```"

        self.assertEqual(block_to_block_type(block), BlockType.CODE)

    def test_unclosed_code_fence_is_paragraph(self):
        self.assertEqual(block_to_block_type("```\nprint('hello')"), BlockType.PARAGRAPH)

    def test_multiline_quote_with_optional_space(self):
        block = "> first line\n>second line"

        self.assertEqual(block_to_block_type(block), BlockType.QUOTE)

    def test_every_line_must_be_a_quote(self):
        block = "> first line\nsecond line"

        self.assertEqual(block_to_block_type(block), BlockType.PARAGRAPH)

    def test_multiline_unordered_list(self):
        block = "- first\n- second"

        self.assertEqual(block_to_block_type(block), BlockType.UNORDERED_LIST)

    def test_unordered_list_requires_space_after_dash(self):
        self.assertEqual(block_to_block_type("-item"), BlockType.PARAGRAPH)

    def test_ordered_list_must_increment_from_one(self):
        block = "1. first\n2. second\n3. third"

        self.assertEqual(block_to_block_type(block), BlockType.ORDERED_LIST)

    def test_invalid_ordered_list_sequences_are_paragraphs(self):
        for block in ("2. starts at two", "1. first\n3. skips two", "1.first"):
            with self.subTest(block=block):
                self.assertEqual(
                    block_to_block_type(block),
                    BlockType.PARAGRAPH,
                )

    def test_normal_text_is_paragraph(self):
        self.assertEqual(
            block_to_block_type("A normal paragraph."),
            BlockType.PARAGRAPH,
        )


if __name__ == "__main__":
    unittest.main()
