"""Tests for the --quadrant-counts option and count_by_quadrant()."""

from pathlib import Path

from aiaudit.catalog import parse_catalog
from aiaudit.cli import main
from aiaudit.scoring import QUADRANTS, ScoredOpportunity, count_by_quadrant

ROOT = Path(__file__).resolve().parent.parent
EXAMPLE = ROOT / "examples" / "bakery.json"


def make_result(impact, effort, key="test_item") -> ScoredOpportunity:
    """Return a result with the given impact and effort."""
    item = {
        "key": key,
        "area": "sales",
        "title": "Test",
        "description": "A test opportunity.",
        "signals": ["has_leads"],
        "base_effort": effort,
    }
    _, items = parse_catalog({"areas": ["sales"], "opportunities": [item]})
    return ScoredOpportunity(items[0], fit=1.0, impact=impact, effort=effort)


def test_count_by_quadrant_of_no_results_is_all_zero():
    assert count_by_quadrant([]) == {name: 0 for name in QUADRANTS}


def test_count_by_quadrant_counts_each_quadrant():
    results = [
        make_result(impact=4, effort=1),  # quick win
        make_result(impact=5, effort=2),  # quick win
        make_result(impact=4, effort=4),  # strategic project
        make_result(impact=1, effort=1),  # small improvement
        make_result(impact=1, effort=5),  # not now
    ]
    assert count_by_quadrant(results) == {
        "quick win": 2,
        "strategic project": 1,
        "small improvement": 1,
        "not now": 1,
    }


def test_count_by_quadrant_keeps_the_quadrant_order():
    assert list(count_by_quadrant([])) == list(QUADRANTS)


def test_quadrant_counts_option_prints_one_line_per_quadrant(capsys):
    assert main(["--answers", str(EXAMPLE), "--quadrant-counts"]) == 0
    lines = capsys.readouterr().out.splitlines()
    assert [line.split(": ")[0] for line in lines] == list(QUADRANTS)
    assert all(line.split(": ")[1].isdigit() for line in lines)


def test_quadrant_counts_sum_to_the_count_option(capsys):
    assert main(["--answers", str(EXAMPLE), "--quadrant-counts"]) == 0
    lines = capsys.readouterr().out.splitlines()
    total = sum(int(line.split(": ")[1]) for line in lines)
    assert main(["--answers", str(EXAMPLE), "--count"]) == 0
    assert total == int(capsys.readouterr().out)


def test_quadrant_counts_prints_zero_for_empty_quadrants(capsys):
    assert main(["--answers", str(EXAMPLE), "--quadrant-counts", "--min-priority", "999"]) == 0
    lines = capsys.readouterr().out.splitlines()
    assert lines == [f"{name}: 0" for name in QUADRANTS]


def test_quadrant_counts_does_not_write_the_out_file(tmp_path, capsys):
    target = tmp_path / "report.md"
    assert main(["--answers", str(EXAMPLE), "--quadrant-counts", "--out", str(target)]) == 0
    assert not target.exists()
