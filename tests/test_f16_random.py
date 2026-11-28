"""Test of F16 for random values of the key ``editor``: the split and the quoting round trip."""

import string
from random import Random

import pytest

from f16_support import assert_problems, guard, settings_of  # noqa: F401
from f16_texts import EDITOR_NOT_A_COMMAND, EDITOR_PLACE
from recipe_menu.datafile import DataFolder
from recipe_menu.settings import Settings

pytestmark = pytest.mark.usefixtures("guard")

ALPHABET = string.ascii_letters + string.digits + "'-=/.:%&^\\" + "麻婆豆腐番茄" + " \t\u00a0\u3000"
SPACES = " \t\u3000"


def _words(rng: Random) -> list[str]:
    """Builds 1 to 4 words of 0 to 8 characters, with at least one character in the first."""
    words = []
    for index in range(rng.randint(1, 4)):
        length = rng.randint(1 if index == 0 else 0, 8)
        words.append("".join(rng.choice(ALPHABET) for _ in range(length)))
    return words


def _write(rng: Random, word: str) -> str:
    """Writes a word as the rule of the split reads it: quoted when it needs it."""
    if not word or any(char.isspace() for char in word):
        return f'"{word}"'
    kind = rng.randint(0, 2)
    if kind == 0:
        return word
    if kind == 1:
        return f'"{word}"'
    cut = rng.randint(0, len(word))
    return word[:cut] + f'"{word[cut:]}"'


def _gap(rng: Random) -> str:
    """Gives 1 to 3 characters of whitespace."""
    return "".join(rng.choice(SPACES) for _ in range(rng.randint(1, 3)))


def _text(rng: Random, words: list[str]) -> str:
    """Joins the written words with whitespace, and may put whitespace at both ends."""
    text = _gap(rng).join(_write(rng, word) for word in words)
    if rng.random() < 0.5:
        text = _gap(rng) + text
    if rng.random() < 0.5:
        text += _gap(rng)
    return text


def _toml(text: str) -> str:
    """Writes the text as a TOML literal string, or as a basic string when it holds ``'``."""
    if "'" not in text:
        return f"'{text}'"
    escaped = text.replace("\\", "\\\\").replace('"', '\\"').replace("\t", "\\t")
    return f'"{escaped}"'


def test_f16_t07_any_words_that_the_rule_can_write_come_back_as_they_were(
    example_folder: DataFolder,
) -> None:
    """For 200 seeds: the words round trip, and one more quotation mark ends inside a part."""
    for seed in range(200):
        rng = Random(seed)  # noqa: S311 - a fixed seed, no security
        words = _words(rng)
        text = _text(rng, words)
        got = settings_of(example_folder, f"editor = {_toml(text)}")
        assert got == (Settings(editor=tuple(words)), ()), (seed, text, words)
        at = rng.randint(0, len(text))
        broken = text[:at] + '"' + text[at:]
        settings, problems = settings_of(example_folder, f"editor = {_toml(broken)}")
        assert settings is None, (seed, broken)
        assert_problems(problems, [(EDITOR_PLACE, EDITOR_NOT_A_COMMAND)])
