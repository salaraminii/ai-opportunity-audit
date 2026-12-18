"""Tests for the --min-cost option that hides opportunities with a low cost level."""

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


def expected_count(costs: list[str], floor: str) -> int:
    """Count the opportunities at this level or higher. An empty cost is hidden."""
    allowed = LEVELS[LEVELS.index(floor) :]
    return sum(1 for cost in costs if cost in allowed)


@pytest.mark.parametrize("level", LEVELS)
def test_min_cost_keeps_only_that_level_or_higher(capsys, level):
    costs = unfiltered_costs(capsys)
    assert printed_count(capsys, ["--min-cost", level]) == f"{expected_count(costs, level)}\n"


def test_min_cost_low_hides_only_opportunities_without_a_cost(capsys):
    costs = unfiltered_costs(capsys)
    assert printed_count(capsys, ["--min-cost", "low"]) == f"{sum(1 for c in costs if c)}\n"


def test_min_cost_high_keeps_only_high_cost_opportunities(capsys):
    assert main(["--answers", str(EXAMPLE), "--format", "csv", "--min-cost", "high"]) == 0
    rows = list(csv.DictReader(io.StringIO(capsys.readouterr().out)))
    assert rows
    assert all(r["cost_per_month"] == "high" for r in rows)


def test_min_cost_and_max_cost_together_keep_one_level(capsys):
    args = ["--min-cost", "medium", "--max-cost", "medium"]
    assert main(["--answers", str(EXAMPLE), "--format", "csv", *args]) == 0
    rows = list(csv.DictReader(io.StringIO(capsys.readouterr().out)))
    assert all(r["cost_per_month"] == "medium" for r in rows)


def test_min_cost_rejects_an_unknown_level(capsys):
    with pytest.raises(SystemExit) as info:
        main(["--answers", str(EXAMPLE), "--min-cost", "free"])
    assert info.value.code == 2
    assert "--min-cost" in capsys.readouterr().err


def test_min_cost_hint_is_printed_when_it_hides_everything(capsys):
    code = main(
        [
            "--answers",
            str(EXAMPLE),
            "--min-priority",
            "99",
            "--min-cost",
            "low",
        ]
    )
    assert code == 0
    assert "Try a lower --min-cost." in capsys.readouterr().err
