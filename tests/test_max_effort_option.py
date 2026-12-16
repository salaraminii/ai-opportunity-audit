"""Tests for the --max-effort option that hides opportunities with a high effort."""

import csv
import io
from pathlib import Path

import pytest

from aiaudit.cli import main

ROOT = Path(__file__).resolve().parent.parent
EXAMPLE = ROOT / "examples" / "bakery.json"


def unfiltered_rows(capsys) -> list[dict]:
    """Return the CSV row of each opportunity that the audit shows without filters."""
    assert main(["--answers", str(EXAMPLE), "--format", "csv"]) == 0
    return list(csv.DictReader(io.StringIO(capsys.readouterr().out)))


def printed_count(capsys, extra: list[str]) -> str:
    assert main(["--answers", str(EXAMPLE), "--count", *extra]) == 0
    return capsys.readouterr().out


def test_max_effort_five_keeps_every_opportunity(capsys):
    total = printed_count(capsys, [])
    assert printed_count(capsys, ["--max-effort", "5"]) == total


@pytest.mark.parametrize("limit", [1, 2, 3, 4])
def test_max_effort_keeps_only_opportunities_at_or_below_the_number(capsys, limit):
    efforts = [int(r["effort"]) for r in unfiltered_rows(capsys)]
    expected = sum(1 for e in efforts if e <= limit)
    assert printed_count(capsys, ["--max-effort", str(limit)]) == f"{expected}\n"


def test_max_effort_keeps_an_opportunity_exactly_at_the_number(capsys):
    rows = unfiltered_rows(capsys)
    limit = int(rows[0]["effort"])
    assert main(["--answers", str(EXAMPLE), "--format", "csv", "--max-effort", str(limit)]) == 0
    kept = list(csv.DictReader(io.StringIO(capsys.readouterr().out)))
    assert any(int(r["effort"]) == limit for r in kept)
    assert all(int(r["effort"]) <= limit for r in kept)


@pytest.mark.parametrize("bad", ["0", "6", "-1", "two", "2.5"])
def test_max_effort_rejects_a_number_outside_one_to_five(capsys, bad):
    with pytest.raises(SystemExit) as info:
        main(["--answers", str(EXAMPLE), "--max-effort", bad])
    assert info.value.code == 2
    assert "--max-effort" in capsys.readouterr().err


def test_max_effort_hint_is_printed_when_it_hides_everything(capsys):
    rows = unfiltered_rows(capsys)
    busy = next(r for r in rows if int(r["effort"]) > 1)
    code = main(
        ["--answers", str(EXAMPLE), "--include", busy["key"], "--max-effort", "1"]
    )
    assert code == 0
    assert "Try a higher --max-effort." in capsys.readouterr().err
