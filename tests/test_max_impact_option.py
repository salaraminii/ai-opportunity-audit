"""Tests for the --max-impact option that hides opportunities with a high impact."""

import csv
import io
from pathlib import Path

import pytest

from aiaudit.cli import main

ROOT = Path(__file__).resolve().parent.parent
EXAMPLE = ROOT / "examples" / "bakery.json"


def unfiltered_impacts(capsys) -> list[int]:
    """Return the impact of each opportunity that the audit shows without filters."""
    assert main(["--answers", str(EXAMPLE), "--format", "csv"]) == 0
    rows = list(csv.DictReader(io.StringIO(capsys.readouterr().out)))
    return [int(r["impact"]) for r in rows]


def printed_count(capsys, extra: list[str]) -> str:
    assert main(["--answers", str(EXAMPLE), "--count", *extra]) == 0
    return capsys.readouterr().out


def test_max_impact_five_keeps_every_opportunity(capsys):
    total = printed_count(capsys, [])
    assert printed_count(capsys, ["--max-impact", "5"]) == total


@pytest.mark.parametrize("threshold", [1, 2, 3, 4])
def test_max_impact_keeps_only_opportunities_at_or_below_the_number(capsys, threshold):
    impacts = unfiltered_impacts(capsys)
    expected = sum(1 for i in impacts if i <= threshold)
    assert printed_count(capsys, ["--max-impact", str(threshold)]) == f"{expected}\n"


def test_max_impact_one_keeps_only_the_lowest_impact(capsys):
    impacts = unfiltered_impacts(capsys)
    expected = impacts.count(1)
    assert printed_count(capsys, ["--max-impact", "1"]) == f"{expected}\n"


def test_max_impact_combines_with_min_impact(capsys):
    impacts = unfiltered_impacts(capsys)
    expected = sum(1 for i in impacts if 2 <= i <= 3)
    args = ["--min-impact", "2", "--max-impact", "3"]
    assert printed_count(capsys, args) == f"{expected}\n"


@pytest.mark.parametrize("text", ["0", "6", "-1"])
def test_max_impact_rejects_a_number_outside_one_to_five(capsys, text):
    with pytest.raises(SystemExit) as err:
        main(["--answers", str(EXAMPLE), "--max-impact", text])
    assert err.value.code == 2
    assert "must be from 1 to 5" in capsys.readouterr().err


def test_max_impact_rejects_a_decimal_number(capsys):
    with pytest.raises(SystemExit) as err:
        main(["--answers", str(EXAMPLE), "--max-impact", "2.5"])
    assert err.value.code == 2
    assert "is not a whole number" in capsys.readouterr().err


def test_max_impact_rejects_text(capsys):
    with pytest.raises(SystemExit) as err:
        main(["--answers", str(EXAMPLE), "--max-impact", "low"])
    assert err.value.code == 2
    assert "is not a whole number" in capsys.readouterr().err


def test_max_impact_warns_when_it_hides_every_opportunity(capsys):
    args = ["--answers", str(EXAMPLE), "--max-impact", "1", "--format", "csv"]
    assert 1 not in unfiltered_impacts(capsys)
    assert main(args) == 0
    err = capsys.readouterr().err
    assert "no opportunity is left" in err
    assert "--max-impact" in err
