"""Tests for the --area-counts option and count_by_area()."""

from pathlib import Path

from aiaudit.catalog import AREAS, parse_catalog
from aiaudit.cli import main
from aiaudit.scoring import ScoredOpportunity, count_by_area

ROOT = Path(__file__).resolve().parent.parent
EXAMPLE = ROOT / "examples" / "bakery.json"


def make_result(area: str) -> ScoredOpportunity:
    """Return a result that is in the given area."""
    item = {
        "key": f"item_{area}",
        "area": area,
        "title": "Test",
        "description": "A test opportunity.",
        "signals": ["has_leads"],
        "base_effort": 2,
    }
    _, items = parse_catalog({"areas": [area], "opportunities": [item]})
    return ScoredOpportunity(items[0], fit=1.0, impact=3, effort=2)


def test_count_by_area_of_no_results_is_all_zero():
    assert count_by_area([]) == {area: 0 for area in AREAS}


def test_count_by_area_counts_each_area():
    first, second = AREAS[0], AREAS[1]
    results = [make_result(first), make_result(first), make_result(second)]
    counts = count_by_area(results)
    assert counts[first] == 2
    assert counts[second] == 1
    assert sum(counts.values()) == 3


def test_count_by_area_keeps_the_area_order():
    assert list(count_by_area([])) == list(AREAS)


def test_area_counts_option_prints_one_line_per_area(capsys):
    assert main(["--answers", str(EXAMPLE), "--area-counts"]) == 0
    lines = capsys.readouterr().out.splitlines()
    assert [line.split(": ")[0] for line in lines] == list(AREAS)
    assert all(line.split(": ")[1].isdigit() for line in lines)


def test_area_counts_sum_to_the_count_option(capsys):
    assert main(["--answers", str(EXAMPLE), "--area-counts"]) == 0
    lines = capsys.readouterr().out.splitlines()
    total = sum(int(line.split(": ")[1]) for line in lines)
    assert main(["--answers", str(EXAMPLE), "--count"]) == 0
    assert total == int(capsys.readouterr().out)
