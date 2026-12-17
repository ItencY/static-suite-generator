import unittest

from markdown_to_html import markdown_to_html_node


class TestMarkdownToHTMLNode(unittest.TestCase):
    def test_paragraphs(self):
        markdown = """
This is **bolded** paragraph
text in a p
tag here

This is another paragraph with _italic_ text and `code` here

"""

        self.assertEqual(
            markdown_to_html_node(markdown).to_html(),
            "<div><p>This is <b>bolded</b> paragraph text in a p tag here</p>"
            "<p>This is another paragraph with <i>italic</i> text and "
            "<code>code</code> here</p></div>",
        )

    def test_codeblock_does_not_parse_inline_markdown(self):
        markdown = """
```
This is text that _should_ remain
the **same** even with inline stuff
```
"""

        self.assertEqual(
            markdown_to_html_node(markdown).to_html(),
            "<div><pre><code>This is text that _should_ remain\n"
            "the **same** even with inline stuff\n"
            "</code></pre></div>",
        )

    def test_heading(self):
        self.assertEqual(
            markdown_to_html_node("## A **heading**").to_html(),
            "<div><h2>A <b>heading</b></h2></div>",
        )

    def test_quote(self):
        markdown = "> A _quoted_ line\n>and another line"

        self.assertEqual(
            markdown_to_html_node(markdown).to_html(),
            "<div><blockquote>A <i>quoted</i> line and another line"
            "</blockquote></div>",
        )

    def test_unordered_list(self):
        markdown = "- **first** item\n- second item"

        self.assertEqual(
            markdown_to_html_node(markdown).to_html(),
            "<div><ul><li><b>first</b> item</li><li>second item</li></ul></div>",
        )

    def test_ordered_list(self):
        markdown = "1. first item\n2. `second` item"

        self.assertEqual(
            markdown_to_html_node(markdown).to_html(),
            "<div><ol><li>first item</li><li><code>second</code> item</li></ol></div>",
        )

    def test_images_and_links(self):
        markdown = "![alt text](image.png) and [a link](https://example.com)"

        self.assertEqual(
            markdown_to_html_node(markdown).to_html(),
            '<div><p><img src="image.png" alt="alt text"></img> and '
            '<a href="https://example.com">a link</a></p></div>',
        )

    def test_empty_markdown_returns_empty_div(self):
        self.assertEqual(markdown_to_html_node("").to_html(), "<div></div>")


if __name__ == "__main__":
    unittest.main()
