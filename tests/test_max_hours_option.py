"""Tests for the --max-hours option that hides opportunities that save many hours."""

import csv
import io
from pathlib import Path

import pytest

from aiaudit.cli import main

ROOT = Path(__file__).resolve().parent.parent
EXAMPLE = ROOT / "examples" / "bakery.json"


def unfiltered_high_hours(capsys) -> list[float]:
    """Return the highest hours estimate of each opportunity. No estimate counts as zero."""
    assert main(["--answers", str(EXAMPLE), "--format", "csv"]) == 0
    rows = list(csv.DictReader(io.StringIO(capsys.readouterr().out)))
    return [float(r["hours_saved_high"]) if r["hours_saved_high"] else 0.0 for r in rows]


def printed_count(capsys, extra: list[str]) -> str:
    assert main(["--answers", str(EXAMPLE), "--count", *extra]) == 0
    return capsys.readouterr().out


def test_max_hours_above_the_highest_estimate_keeps_every_opportunity(capsys):
    total = printed_count(capsys, [])
    too_many = max(unfiltered_high_hours(capsys)) + 1
    assert printed_count(capsys, ["--max-hours", f"{too_many:g}"]) == total


def test_max_hours_keeps_only_opportunities_at_or_below_the_number(capsys):
    highs = unfiltered_high_hours(capsys)
    for threshold in (0, 1, 2, 5):
        expected = sum(1 for h in highs if h <= threshold)
        assert printed_count(capsys, ["--max-hours", str(threshold)]) == f"{expected}\n"


def test_max_hours_keeps_an_opportunity_exactly_at_the_number(capsys):
    highs = [h for h in unfiltered_high_hours(capsys) if h > 0]
    bottom = min(highs)
    assert printed_count(capsys, ["--max-hours", f"{bottom:g}"]) == (
        f"{sum(1 for h in unfiltered_high_hours(capsys) if h <= bottom)}\n"
    )


def test_max_hours_zero_keeps_only_opportunities_without_hours(capsys):
    highs = unfiltered_high_hours(capsys)
    assert printed_count(capsys, ["--max-hours", "0"]) == f"{highs.count(0.0)}\n"


def test_max_hours_rejects_a_negative_number(capsys):
    with pytest.raises(SystemExit):
        main(["--answers", str(EXAMPLE), "--max-hours", "-1"])
    assert "must be 0 or more" in capsys.readouterr().err


def test_max_hours_rejects_text(capsys):
    with pytest.raises(SystemExit):
        main(["--answers", str(EXAMPLE), "--max-hours", "many"])
    assert "is not a number" in capsys.readouterr().err


def test_max_hours_warns_when_it_hides_every_opportunity(capsys):
    lowest = min(unfiltered_high_hours(capsys))
    if lowest == 0:
        pytest.skip("the example has an opportunity with no hours, so nothing is hidden")
    number = f"{lowest / 2:g}"
    assert main(["--answers", str(EXAMPLE), "--max-hours", number, "--format", "csv"]) == 0
    assert "--max-hours" in capsys.readouterr().err
