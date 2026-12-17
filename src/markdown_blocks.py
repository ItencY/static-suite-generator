from enum import Enum
import re


class BlockType(Enum):
    PARAGRAPH = "paragraph"
    HEADING = "heading"
    CODE = "code"
    QUOTE = "quote"
    UNORDERED_LIST = "unordered_list"
    ORDERED_LIST = "ordered_list"


def markdown_to_blocks(markdown: str) -> list[str]:
    blocks = []
    for block in markdown.split("\n\n"):
        stripped_block = block.strip()
        if stripped_block:
            blocks.append(stripped_block)
    return blocks


def block_to_block_type(block: str) -> BlockType:
    lines = block.splitlines()

    if not lines:
        return BlockType.PARAGRAPH

    if re.fullmatch(r"#{1,6} .*\S.*", lines[0]):
        return BlockType.HEADING

    if len(lines) >= 2 and lines[0] == "```" and lines[-1] == "```":
        return BlockType.CODE

    if all(line.startswith(">") for line in lines):
        return BlockType.QUOTE

    if all(line.startswith("- ") for line in lines):
        return BlockType.UNORDERED_LIST

    expected_number = 1
    for line in lines:
        match = re.match(r"(\d+)\. ", line)
        if match is None or int(match.group(1)) != expected_number:
            break
        expected_number += 1
    else:
        return BlockType.ORDERED_LIST

    return BlockType.PARAGRAPH
