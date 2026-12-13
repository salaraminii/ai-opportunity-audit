"""Tests for the --max-cost option that hides opportunities with a high cost level."""

import csv
import io
from pathlib import Path

import pytest

from aiaudit.catalog import COST_LEVELS
from aiaudit.cli import main

ROOT = Path(__file__).resolve().parent.parent
EXAMPLE = ROOT / "examples" / "bakery.json"
LEVELS = list(COST_LEVELS)


def printed_count(capsys, extra: list[str]) -> str:
    assert main(["--answers", str(EXAMPLE), "--count", *extra]) == 0
    return capsys.readouterr().out


def unfiltered_costs(capsys) -> list[str]:
    """Return the cost_per_month value of each opportunity in the CSV report, with no filter."""
    assert main(["--answers", str(EXAMPLE), "--format", "csv"]) == 0
    rows = list(csv.DictReader(io.StringIO(capsys.readouterr().out)))
    return [r["cost_per_month"] for r in rows]


def expected_count(costs: list[str], limit: str) -> int:
    """Count the opportunities at this level or lower. An empty cost is kept."""
    allowed = LEVELS[: LEVELS.index(limit) + 1]
    return sum(1 for cost in costs if cost == "" or cost in allowed)


@pytest.mark.parametrize("level", LEVELS)
def test_max_cost_keeps_only_that_level_or_lower(capsys, level):
    costs = unfiltered_costs(capsys)
    assert printed_count(capsys, ["--max-cost", level]) == f"{expected_count(costs, level)}\n"


def test_max_cost_high_keeps_every_opportunity(capsys):
    total = printed_count(capsys, [])
    assert printed_count(capsys, ["--max-cost", "high"]) == total


def test_max_cost_low_hides_some_opportunities(capsys):
    total = int(printed_count(capsys, []))
    kept = int(printed_count(capsys, ["--max-cost", "low"]))
    assert 0 < kept < total


def test_max_cost_rejects_an_unknown_level(capsys):
    with pytest.raises(SystemExit) as err:
        main(["--answers", str(EXAMPLE), "--max-cost", "free"])
    assert err.value.code == 2
    assert "not a cost level" in capsys.readouterr().err


def test_max_cost_is_applied_in_the_csv_report(capsys):
    costs = unfiltered_costs(capsys)
    assert main(["--answers", str(EXAMPLE), "--format", "csv", "--max-cost", "low"]) == 0
    rows = list(csv.DictReader(io.StringIO(capsys.readouterr().out)))
    assert len(rows) == expected_count(costs, "low")
    assert all(r["cost_per_month"] in ("", "low") for r in rows)


def test_max_cost_warns_when_it_hides_every_opportunity(capsys):
    args = ["--answers", str(EXAMPLE), "--min-priority", "99", "--max-cost", "low"]
    assert main(args) == 0
    err = capsys.readouterr().err
    assert "no opportunity is left" in err
    assert "--max-cost" in err
