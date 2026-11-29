"""The check of the key ``editor`` of ``settings.toml``, and the split of its text into words."""

from collections.abc import Mapping

from recipe_menu.datafile import Report, read_text
from recipe_menu.settings.messages import EDITOR, EDITOR_NOT_A_COMMAND


def split_words(text: str) -> tuple[str, ...] | None:
    """Splits the text of the key ``editor`` into words.

    Whitespace outside double quotation marks separates words. A double quotation mark starts or
    ends a quoted part and is not part of the word. A word may join quoted and plain parts, and
    ``""`` alone is an empty word. Every other character stands for itself.

    Args:
        text: The text of the key.

    Returns:
        The words in their order, or ``None`` when the text ends inside a quoted part.
    """
    words: list[str] = []
    current: list[str] = []
    started = False
    quoted = False
    for character in text:
        if character == '"':
            quoted = not quoted
            started = True
        elif character.isspace() and not quoted:
            if started:
                words.append("".join(current))
                current, started = [], False
        else:
            current.append(character)
            started = True
    if quoted:
        return None
    if started:
        words.append("".join(current))
    return tuple(words)


def read_editor(table: Mapping[str, object], report: Report) -> tuple[str, ...] | None:
    """Reads the ``editor`` of the file.

    Args:
        table: The table of the file.
        report: Where the problems go.

    Returns:
        The program and its options, or ``None`` when the key is missing or its value gave a
        problem. A value gives at most one problem: ``NOT_A_TEXT`` or ``EMPTY_TEXT`` from
        ``read_text``, or ``EDITOR_NOT_A_COMMAND`` when the text ends inside a quoted part, its
        first word is empty, or a word holds U+0000.
    """
    if "editor" not in table:
        return None
    place = EDITOR.to_bitext()
    text = read_text(table, "editor", place, report)
    if text is None:
        return None
    words = split_words(text)
    if words is None or not words[0] or any("\x00" in word for word in words):
        report.add(place, EDITOR_NOT_A_COMMAND)
        return None
    return words
