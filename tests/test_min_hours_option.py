"""Tests for the --min-hours option that hides opportunities that save few hours."""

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


def test_min_hours_zero_keeps_every_opportunity(capsys):
    total = printed_count(capsys, [])
    assert printed_count(capsys, ["--min-hours", "0"]) == total


@pytest.mark.parametrize("threshold", [0.5, 2, 5])
def test_min_hours_keeps_only_opportunities_at_or_above_the_number(capsys, threshold):
    highs = unfiltered_high_hours(capsys)
    expected = sum(1 for h in highs if h >= threshold)
    assert printed_count(capsys, ["--min-hours", str(threshold)]) == f"{expected}\n"


def test_min_hours_keeps_an_opportunity_exactly_at_the_number(capsys):
    highs = unfiltered_high_hours(capsys)
    top = max(highs)
    assert top > 0
    assert printed_count(capsys, ["--min-hours", f"{top:g}"]) == f"{highs.count(top)}\n"


def test_min_hours_hides_every_opportunity_above_the_highest_estimate(capsys):
    highs = unfiltered_high_hours(capsys)
    too_many = max(highs) + 1
    assert printed_count(capsys, ["--min-hours", f"{too_many:g}"]) == "0\n"


def test_min_hours_rejects_a_negative_number(capsys):
    with pytest.raises(SystemExit) as err:
        main(["--answers", str(EXAMPLE), "--min-hours", "-1"])
    assert err.value.code == 2
    assert "must be 0 or more" in capsys.readouterr().err


def test_min_hours_rejects_text(capsys):
    with pytest.raises(SystemExit) as err:
        main(["--answers", str(EXAMPLE), "--min-hours", "many"])
    assert err.value.code == 2
    assert "is not a number" in capsys.readouterr().err


def test_min_hours_warns_when_it_hides_every_opportunity(capsys):
    args = ["--answers", str(EXAMPLE), "--min-hours", "999", "--format", "csv"]
    assert main(args) == 0
    err = capsys.readouterr().err
    assert "no opportunity is left" in err
    assert "--min-hours" in err
