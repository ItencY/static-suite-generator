from textnode import TextNode, TextType


def main() -> None:
    textnode = TextNode("Hello, World!", text_type=TextType.TEXT, url="https://example.com")
    print(textnode)

main()