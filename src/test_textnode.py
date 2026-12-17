import unittest
from typing import cast
from textnode import TextNode, TextType, text_node_to_html_node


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



if __name__ == "__main__":
    unittest.main()