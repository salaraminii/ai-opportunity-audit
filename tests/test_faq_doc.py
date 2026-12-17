"""Tests that docs/faq.md has valid links and uses only real command-line options."""

import io
import re
from contextlib import redirect_stdout
from pathlib import Path

import pytest

from aiaudit.cli import main

ROOT = Path(__file__).resolve().parent.parent
FAQ_PATH = ROOT / "docs" / "faq.md"
FAQ = FAQ_PATH.read_text(encoding="utf-8")
QUESTIONS = [line[3:] for line in FAQ.splitlines() if line.startswith("## ")]
LINK = re.compile(r"\]\(([^)\s]+)\)")
OPTION = re.compile(r"(?<![\w-])(--[a-z][a-z-]*)")


def help_text() -> str:
    out = io.StringIO()
    with redirect_stdout(out), pytest.raises(SystemExit):
        main(["--help"])
    return out.getvalue()


def test_faq_has_a_title_and_questions():
    assert FAQ.startswith("# Frequently asked questions")
    assert len(QUESTIONS) >= 5


def test_every_question_ends_with_a_question_mark():
    for question in QUESTIONS:
        assert question.endswith("?"), question


def test_every_link_points_to_an_existing_file():
    for target in LINK.findall(FAQ):
        assert (FAQ_PATH.parent / target).is_file(), target


def test_every_option_named_in_the_faq_exists():
    help_output = help_text()
    for option in set(OPTION.findall(FAQ)):
        assert option in help_output, option


def test_readme_links_the_faq():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    assert "docs/faq.md" in readme
