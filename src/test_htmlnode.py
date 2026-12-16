import unittest

from htmlnode import HTMLNode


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


if __name__ == "__main__":
    unittest.main()
