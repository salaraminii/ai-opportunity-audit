"""Tests for the --cost-counts option and count_by_cost()."""

from pathlib import Path

from aiaudit.catalog import COST_LEVELS, parse_catalog
from aiaudit.cli import main
from aiaudit.scoring import NO_COST_LABEL, ScoredOpportunity, count_by_cost

ROOT = Path(__file__).resolve().parent.parent
EXAMPLE = ROOT / "examples" / "bakery.json"


def make_result(cost: str | None, key="test_item") -> ScoredOpportunity:
    """Return a result with the given cost level (or None for no estimate)."""
    item = {
        "key": key,
        "area": "sales",
        "title": "Test",
        "description": "A test opportunity.",
        "signals": ["has_leads"],
        "base_effort": 2,
    }
    if cost is not None:
        item["cost_per_month"] = cost
    _, items = parse_catalog({"areas": ["sales"], "opportunities": [item]})
    return ScoredOpportunity(items[0], fit=1.0, impact=3, effort=2)


def test_count_by_cost_of_no_results_is_all_zero():
    expected = {level: 0 for level in COST_LEVELS} | {NO_COST_LABEL: 0}
    assert count_by_cost([]) == expected


def test_count_by_cost_counts_each_level_and_no_estimate():
    results = [
        make_result("low"),
        make_result("low"),
        make_result("high"),
        make_result(None),
    ]
    assert count_by_cost(results) == {
        "low": 2,
        "medium": 0,
        "high": 1,
        NO_COST_LABEL: 1,
    }


def test_count_by_cost_keeps_the_level_order_and_ends_with_no_estimate():
    assert list(count_by_cost([])) == [*COST_LEVELS, NO_COST_LABEL]


def test_cost_counts_option_prints_one_line_per_level(capsys):
    assert main(["--answers", str(EXAMPLE), "--cost-counts"]) == 0
    lines = capsys.readouterr().out.splitlines()
    assert [line.split(": ")[0] for line in lines] == [*COST_LEVELS, NO_COST_LABEL]
    assert all(line.split(": ")[1].isdigit() for line in lines)


def test_cost_counts_sum_to_the_count_option(capsys):
    assert main(["--answers", str(EXAMPLE), "--cost-counts"]) == 0
    lines = capsys.readouterr().out.splitlines()
    total = sum(int(line.split(": ")[1]) for line in lines)
    assert main(["--answers", str(EXAMPLE), "--count"]) == 0
    assert total == int(capsys.readouterr().out)


def test_cost_counts_option_works_with_a_filter(capsys):
    assert main(["--answers", str(EXAMPLE), "--max-cost", "low", "--cost-counts"]) == 0
    lines = capsys.readouterr().out.splitlines()
    counts = {line.split(": ")[0]: int(line.split(": ")[1]) for line in lines}
    assert counts["medium"] == 0
    assert counts["high"] == 0
