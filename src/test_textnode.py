import unittest
from typing import cast
from textnode import (
    TextNode,
    TextType,
    extract_markdown_images,
    extract_markdown_links,
    split_nodes_delimiter,
    split_nodes_image,
    split_nodes_link,
    text_node_to_html_node,
    text_to_textnodes,
)


class TestTextNode(unittest.TestCase):
    def test_text_conversion(self):
        html_node = text_node_to_html_node(
            TextNode("This is a text node", TextType.TEXT)
        )

        self.assertIsNone(html_node.tag)
        self.assertEqual(html_node.value, "This is a text node")

    def test_bold_conversion(self):
        html_node = text_node_to_html_node(TextNode("bold", TextType.BOLD))

        self.assertEqual(html_node.tag, "b")
        self.assertEqual(html_node.value, "bold")

    def test_italic_conversion(self):
        html_node = text_node_to_html_node(TextNode("italic", TextType.ITALIC))

        self.assertEqual(html_node.tag, "i")
        self.assertEqual(html_node.value, "italic")

    def test_code_conversion(self):
        html_node = text_node_to_html_node(TextNode("code", TextType.CODE))

        self.assertEqual(html_node.tag, "code")
        self.assertEqual(html_node.value, "code")

    def test_link_conversion(self):
        html_node = text_node_to_html_node(
            TextNode("link text", TextType.LINK, "https://example.com")
        )

        self.assertEqual(html_node.tag, "a")
        self.assertEqual(html_node.value, "link text")
        self.assertEqual(html_node.props, {"href": "https://example.com"})

    def test_image_conversion(self):
        html_node = text_node_to_html_node(
            TextNode("alt text", TextType.IMAGE, "image.png")
        )

        self.assertEqual(html_node.tag, "img")
        self.assertEqual(html_node.value, "")
        self.assertEqual(html_node.props, {"src": "image.png", "alt": "alt text"})

    def test_unknown_text_type_raises_value_error(self):
        with self.assertRaises(ValueError):
            text_node_to_html_node(TextNode("unknown", cast(TextType, "unknown")))

    def test_eq(self):
        node = TextNode("This is a text node", TextType.BOLD)
        node2 = TextNode("This is a text node", TextType.BOLD)
        self.assertEqual(node, node2)
        
    def test_eq_with_url(self):
        node = TextNode("This is a link node", TextType.LINK, "https://boot.dev")
        node2 = TextNode("This is a link node", TextType.LINK, "https://boot.dev")
        self.assertEqual(node, node2)

    def test_not_eq_different_text(self):
        node = TextNode("This is a text node", TextType.BOLD)
        node2 = TextNode("This is a different text node", TextType.BOLD)
        self.assertNotEqual(node, node2)

    def test_not_eq_different_text_type(self):
        node = TextNode("This is a text node", TextType.BOLD)
        node2 = TextNode("This is a text node", TextType.ITALIC)
        self.assertNotEqual(node, node2)

    def test_not_eq_none_url(self):
        node = TextNode("This is a text node", TextType.LINK, "https://boot.dev")
        node2 = TextNode("This is a text node", TextType.LINK)  # Defaults to url=None
        self.assertNotEqual(node, node2)


class TestSplitNodesDelimiter(unittest.TestCase):
    def test_splits_code_delimiter(self):
        node = TextNode("This is text with a `code block` word")

        self.assertEqual(
            split_nodes_delimiter([node], "`", TextType.CODE),
            [
                TextNode("This is text with a ", TextType.TEXT),
                TextNode("code block", TextType.CODE),
                TextNode(" word", TextType.TEXT),
            ],
        )

    def test_splits_bold_delimiter(self):
        node = TextNode("This is **bold** text")

        self.assertEqual(
            split_nodes_delimiter([node], "**", TextType.BOLD),
            [
                TextNode("This is ", TextType.TEXT),
                TextNode("bold", TextType.BOLD),
                TextNode(" text", TextType.TEXT),
            ],
        )

    def test_splits_italic_delimiter(self):
        node = TextNode("This is _italic_ text")

        self.assertEqual(
            split_nodes_delimiter([node], "_", TextType.ITALIC),
            [
                TextNode("This is ", TextType.TEXT),
                TextNode("italic", TextType.ITALIC),
                TextNode(" text", TextType.TEXT),
            ],
        )

    def test_splits_multiple_delimited_sections(self):
        node = TextNode("`first` and `second`")

        self.assertEqual(
            split_nodes_delimiter([node], "`", TextType.CODE),
            [
                TextNode("first", TextType.CODE),
                TextNode(" and ", TextType.TEXT),
                TextNode("second", TextType.CODE),
            ],
        )

    def test_preserves_non_text_nodes(self):
        node = TextNode("already bold", TextType.BOLD)

        result = split_nodes_delimiter([node], "`", TextType.CODE)

        self.assertEqual(result, [node])
        self.assertIs(result[0], node)

    def test_splits_text_nodes_and_keeps_non_text_nodes_in_order(self):
        first = TextNode("before `code` after")
        bold = TextNode("bold", TextType.BOLD)
        last = TextNode("last")

        self.assertEqual(
            split_nodes_delimiter([first, bold, last], "`", TextType.CODE),
            [
                TextNode("before ", TextType.TEXT),
                TextNode("code", TextType.CODE),
                TextNode(" after", TextType.TEXT),
                bold,
                last,
            ],
        )

    def test_unmatched_delimiter_raises_value_error(self):
        with self.assertRaisesRegex(ValueError, "Unmatched delimiter"):
            split_nodes_delimiter(
                [TextNode("This has `no closing delimiter")],
                "`",
                TextType.CODE,
            )

    def test_empty_delimiter_raises_value_error(self):
        with self.assertRaisesRegex(ValueError, "cannot be empty"):
            split_nodes_delimiter([TextNode("text")], "", TextType.CODE)


class TestMarkdownExtraction(unittest.TestCase):
    def test_extract_markdown_images(self):
        matches = extract_markdown_images(
            "This is text with an ![image](https://i.imgur.com/zjjcJKZ.png)"
        )

        self.assertListEqual(
            [("image", "https://i.imgur.com/zjjcJKZ.png")],
            matches,
        )

    def test_extract_multiple_markdown_images(self):
        text = (
            "![rick roll](https://i.imgur.com/aKaOqIh.gif) and "
            "![obi wan](https://i.imgur.com/fJRm4Vk.jpeg)"
        )

        self.assertEqual(
            extract_markdown_images(text),
            [
                ("rick roll", "https://i.imgur.com/aKaOqIh.gif"),
                ("obi wan", "https://i.imgur.com/fJRm4Vk.jpeg"),
            ],
        )

    def test_extract_markdown_links(self):
        text = (
            "This is text with a link [to boot dev](https://www.boot.dev) and "
            "[to youtube](https://www.youtube.com/@bootdotdev)"
        )

        self.assertEqual(
            extract_markdown_links(text),
            [
                ("to boot dev", "https://www.boot.dev"),
                ("to youtube", "https://www.youtube.com/@bootdotdev"),
            ],
        )

    def test_link_extraction_excludes_images(self):
        text = "![an image](image.png) and [a link](https://example.com)"

        self.assertEqual(
            extract_markdown_links(text),
            [("a link", "https://example.com")],
        )

    def test_extract_markdown_returns_empty_list_when_no_match(self):
        text = "Plain text without markdown links or images"

        self.assertEqual(extract_markdown_images(text), [])
        self.assertEqual(extract_markdown_links(text), [])


class TestSplitNodesImageAndLink(unittest.TestCase):
    def test_split_images(self):
        node = TextNode(
            "This is text with an ![image](https://i.imgur.com/zjjcJKZ.png) and "
            "another ![second image](https://i.imgur.com/3elNhQu.png)",
            TextType.TEXT,
        )

        self.assertListEqual(
            [
                TextNode("This is text with an ", TextType.TEXT),
                TextNode(
                    "image", TextType.IMAGE, "https://i.imgur.com/zjjcJKZ.png"
                ),
                TextNode(" and another ", TextType.TEXT),
                TextNode(
                    "second image",
                    TextType.IMAGE,
                    "https://i.imgur.com/3elNhQu.png",
                ),
            ],
            split_nodes_image([node]),
        )

    def test_split_links(self):
        node = TextNode(
            "This is text with a link [to boot dev](https://www.boot.dev) and "
            "[to youtube](https://www.youtube.com/@bootdotdev)",
            TextType.TEXT,
        )

        self.assertListEqual(
            [
                TextNode("This is text with a link ", TextType.TEXT),
                TextNode("to boot dev", TextType.LINK, "https://www.boot.dev"),
                TextNode(" and ", TextType.TEXT),
                TextNode(
                    "to youtube",
                    TextType.LINK,
                    "https://www.youtube.com/@bootdotdev",
                ),
            ],
            split_nodes_link([node]),
        )

    def test_split_nodes_preserves_non_text_nodes(self):
        image = TextNode("already an image", TextType.IMAGE, "image.png")
        link = TextNode("already a link", TextType.LINK, "https://example.com")

        image_result = split_nodes_image([image])
        link_result = split_nodes_link([link])

        self.assertIs(image_result[0], image)
        self.assertIs(link_result[0], link)

    def test_split_nodes_preserves_text_without_matches(self):
        node = TextNode("plain text")

        self.assertEqual(
            split_nodes_image([node]),
            [TextNode("plain text", TextType.TEXT)],
        )
        self.assertEqual(
            split_nodes_link([node]),
            [TextNode("plain text", TextType.TEXT)],
        )

    def test_split_links_does_not_split_images(self):
        node = TextNode("![image](image.png)")

        self.assertEqual(
            split_nodes_link([node]),
            [TextNode("![image](image.png)", TextType.TEXT)],
        )

    def test_split_nodes_keeps_multiple_nodes_in_order(self):
        first = TextNode("before ![image](image.png)")
        existing_link = TextNode("existing link", TextType.LINK, "link")
        last = TextNode("after")

        self.assertEqual(
            split_nodes_image([first, existing_link, last]),
            [
                TextNode("before ", TextType.TEXT),
                TextNode("image", TextType.IMAGE, "image.png"),
                existing_link,
                last,
            ],
        )


class TestTextToTextNodes(unittest.TestCase):
    def test_converts_all_markdown_syntax(self):
        text = (
            "This is **text** with an _italic_ word and a `code block` and an "
            "![obi wan image](https://i.imgur.com/fJRm4Vk.jpeg) and a "
            "[link](https://boot.dev)"
        )

        self.assertEqual(
            text_to_textnodes(text),
            [
                TextNode("This is ", TextType.TEXT),
                TextNode("text", TextType.BOLD),
                TextNode(" with an ", TextType.TEXT),
                TextNode("italic", TextType.ITALIC),
                TextNode(" word and a ", TextType.TEXT),
                TextNode("code block", TextType.CODE),
                TextNode(" and an ", TextType.TEXT),
                TextNode(
                    "obi wan image",
                    TextType.IMAGE,
                    "https://i.imgur.com/fJRm4Vk.jpeg",
                ),
                TextNode(" and a ", TextType.TEXT),
                TextNode("link", TextType.LINK, "https://boot.dev"),
            ],
        )

    def test_plain_text_returns_single_text_node(self):
        self.assertEqual(
            text_to_textnodes("plain text"),
            [TextNode("plain text", TextType.TEXT)],
        )



if __name__ == "__main__":
    unittest.main()