"""Tests for the --bottom option that shows the last opportunities in the sort order."""

import csv
import io
from pathlib import Path

import pytest

from aiaudit.cli import main

ROOT = Path(__file__).resolve().parent.parent
EXAMPLE = ROOT / "examples" / "bakery.json"


def shown_keys(capsys, extra: list[str]) -> list[str]:
    """Return the opportunity keys in the CSV report for the given options."""
    assert main(["--answers", str(EXAMPLE), "--format", "csv", *extra]) == 0
    rows = csv.DictReader(io.StringIO(capsys.readouterr().out))
    return [r["key"] for r in rows]


def test_bottom_shows_the_last_opportunities_of_the_default_order(capsys):
    keys = shown_keys(capsys, [])
    assert shown_keys(capsys, ["--bottom", "2"]) == keys[-2:]


def test_bottom_one_shows_only_the_last_opportunity(capsys):
    keys = shown_keys(capsys, [])
    assert shown_keys(capsys, ["--bottom", "1"]) == keys[-1:]


def test_bottom_runs_after_top(capsys):
    keys = shown_keys(capsys, [])
    assert shown_keys(capsys, ["--top", "3", "--bottom", "2"]) == keys[1:3]


def test_bottom_follows_the_sort_key(capsys):
    keys = shown_keys(capsys, ["--sort", "effort"])
    assert shown_keys(capsys, ["--sort", "effort", "--bottom", "2"]) == keys[-2:]


def test_bottom_larger_than_the_list_keeps_every_opportunity(capsys):
    keys = shown_keys(capsys, [])
    assert shown_keys(capsys, ["--bottom", "999"]) == keys


def test_bottom_count_matches_the_number(capsys):
    total = len(shown_keys(capsys, []))
    assert main(["--answers", str(EXAMPLE), "--count", "--bottom", "4"]) == 0
    assert capsys.readouterr().out == f"{min(4, total)}\n"


@pytest.mark.parametrize("bad", ["0", "-2", "three", "1.5"])
def test_bottom_rejects_a_number_below_one(capsys, bad):
    with pytest.raises(SystemExit) as info:
        main(["--answers", str(EXAMPLE), "--bottom", bad])
    assert info.value.code == 2
    assert "--bottom" in capsys.readouterr().err
