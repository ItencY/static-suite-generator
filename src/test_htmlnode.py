import unittest

from htmlnode import HTMLNode, LeafNode, ParentNode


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


class TestParentNode(unittest.TestCase):
    def test_parent_to_html_with_children(self):
        child_node = LeafNode("span", "child")
        parent_node = ParentNode("div", [child_node])

        self.assertEqual(parent_node.to_html(), "<div><span>child</span></div>")

    def test_parent_to_html_with_grandchildren(self):
        grandchild_node = LeafNode("b", "grandchild")
        child_node = ParentNode("span", [grandchild_node])
        parent_node = ParentNode("div", [child_node])

        self.assertEqual(
            parent_node.to_html(),
            "<div><span><b>grandchild</b></span></div>",
        )

    def test_parent_to_html_with_multiple_children(self):
        node = ParentNode(
            "p",
            [
                LeafNode("b", "Bold text"),
                LeafNode(None, "Normal text"),
                LeafNode("i", "italic text"),
                LeafNode(None, "Normal text"),
            ],
        )

        self.assertEqual(
            node.to_html(),
            "<p><b>Bold text</b>Normal text<i>italic text</i>Normal text</p>",
        )

    def test_parent_to_html_with_no_children(self):
        node = ParentNode("div", [])

        self.assertEqual(node.to_html(), "<div></div>")

    def test_parent_to_html_with_props(self):
        node = ParentNode("div", [], {"class": "container"})

        self.assertEqual(node.to_html(), '<div class="container"></div>')

    def test_parent_requires_tag_and_children(self):
        with self.assertRaises(TypeError):
            ParentNode(children=[])
        with self.assertRaises(TypeError):
            ParentNode("div")

    def test_parent_to_html_without_tag_raises_value_error(self):
        node = ParentNode("div", [])
        node.tag = None

        with self.assertRaisesRegex(ValueError, "no tag"):
            node.to_html()

    def test_parent_to_html_without_children_raises_value_error(self):
        node = ParentNode("div", [])
        node.children = None

        with self.assertRaisesRegex(ValueError, "no children"):
            node.to_html()


if __name__ == "__main__":
    unittest.main()
