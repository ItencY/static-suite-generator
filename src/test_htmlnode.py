import unittest

from htmlnode import HTMLNode, LeafNode


class TestHTMLNode(unittest.TestCase):
    def test_fields_default_to_none(self):
        node = HTMLNode()

        self.assertIsNone(node.tag)
        self.assertIsNone(node.value)
        self.assertIsNone(node.children)
        self.assertIsNone(node.props)

    def test_fields_accept_values(self):
        children = [HTMLNode(value="child")]
        props = {"class": "example"}

        node = HTMLNode("div", "text", children, props)

        self.assertEqual(node.tag, "div")
        self.assertEqual(node.value, "text")
        self.assertIs(node.children, children)
        self.assertIs(node.props, props)


class TestLeafNode(unittest.TestCase):
    def test_leaf_to_html_p(self):
        node = LeafNode("p", "Hello, world!")

        self.assertEqual(node.to_html(), "<p>Hello, world!</p>")

    def test_leaf_to_html_with_props(self):
        node = LeafNode("a", "Click me!", {"href": "https://www.google.com"})

        self.assertEqual(
            node.to_html(),
            '<a href="https://www.google.com">Click me!</a>',
        )

    def test_leaf_without_tag_returns_raw_text(self):
        node = LeafNode(None, "raw text", {"class": "ignored"})

        self.assertEqual(node.to_html(), "raw text")

    def test_leaf_without_value_raises_value_error(self):
        node = LeafNode("p", None)

        with self.assertRaises(ValueError):
            node.to_html()

    def test_repr_excludes_children(self):
        node = LeafNode("p", "Hello, world!")

        self.assertEqual(
            repr(node),
            "LeafNode(tag=p, value=Hello, world!, props=None)",
        )


if __name__ == "__main__":
    unittest.main()
