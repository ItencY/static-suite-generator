from htmlnode import HTMLNode, ParentNode
from markdown_blocks import BlockType, block_to_block_type, markdown_to_blocks
from textnode import TextNode, TextType, text_node_to_html_node, text_to_textnodes


def text_to_children(text: str) -> list[HTMLNode]:
    return [
        text_node_to_html_node(text_node)
        for text_node in text_to_textnodes(text)
    ]


def _block_to_html_node(block: str, block_type: BlockType) -> ParentNode:
    if block_type == BlockType.PARAGRAPH:
        text = " ".join(block.splitlines())
        return ParentNode("p", text_to_children(text))

    if block_type == BlockType.HEADING:
        heading_line = block.splitlines()[0]
        heading_level = len(heading_line.split(" ", 1)[0])
        heading_text = heading_line[heading_level + 1 :]
        return ParentNode(f"h{heading_level}", text_to_children(heading_text))

    if block_type == BlockType.CODE:
        code_text = "\n".join(block.splitlines()[1:-1]) + "\n"
        code_node = text_node_to_html_node(TextNode(code_text, TextType.CODE))
        return ParentNode("pre", [code_node])

    if block_type == BlockType.QUOTE:
        quote_text = " ".join(
            line[1:].lstrip(" ") for line in block.splitlines()
        )
        return ParentNode("blockquote", text_to_children(quote_text))

    if block_type in (BlockType.UNORDERED_LIST, BlockType.ORDERED_LIST):
        tag = "ul" if block_type == BlockType.UNORDERED_LIST else "ol"
        list_items = []
        for line in block.splitlines():
            item_text = line[2:] if tag == "ul" else line.split(". ", 1)[1]
            list_items.append(ParentNode("li", text_to_children(item_text)))
        return ParentNode(tag, list_items)

    raise ValueError(f"Unsupported block type: {block_type}")


def markdown_to_html_node(markdown: str) -> ParentNode:
    block_nodes: list[HTMLNode] = [
        _block_to_html_node(block, block_to_block_type(block))
        for block in markdown_to_blocks(markdown)
    ]
    return ParentNode("div", block_nodes)
