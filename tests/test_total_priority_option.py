"""Tests for the --total-priority option and total_priority()."""

from pathlib import Path

from aiaudit.catalog import parse_catalog
from aiaudit.cli import load_answers, main
from aiaudit.scoring import ScoredOpportunity, score, total_priority

ROOT = Path(__file__).resolve().parent.parent
EXAMPLE = ROOT / "examples" / "bakery.json"


def make_result(impact: int, effort: int) -> ScoredOpportunity:
    """Return a result with the given impact and effort and full fit."""
    item = {
        "key": "test_item",
        "area": "sales",
        "title": "Test",
        "description": "A test opportunity.",
        "signals": ["has_leads"],
        "base_effort": 2,
    }
    _, items = parse_catalog({"areas": ["sales"], "opportunities": [item]})
    return ScoredOpportunity(items[0], fit=1.0, impact=impact, effort=effort)


def test_total_of_no_results_is_zero():
    assert total_priority([]) == 0.0


def test_total_is_the_sum_of_the_priorities():
    # Priorities are 4.0 (impact 4, effort 1) and 1.5 (impact 3, effort 2).
    results = [make_result(4, 1), make_result(3, 2)]
    assert total_priority(results) == 5.5


def test_total_priority_option_prints_one_number_and_no_report(capsys):
    assert main(["--answers", str(EXAMPLE), "--total-priority"]) == 0
    out = capsys.readouterr().out
    assert out.count("\n") == 1
    assert "#" not in out
    float(out)


def test_total_priority_option_matches_scored_results(capsys):
    _, answers, weights, industry = load_answers(EXAMPLE)
    expected = total_priority(score(answers, weights, industry))
    assert main(["--answers", str(EXAMPLE), "--total-priority"]) == 0
    assert float(capsys.readouterr().out) == expected


def test_total_priority_option_prints_zero_when_filters_leave_none(capsys):
    assert main(
        ["--answers", str(EXAMPLE), "--total-priority", "--min-priority", "999"]
    ) == 0
    assert capsys.readouterr().out == "0.00\n"


def test_total_priority_option_respects_top(capsys):
    assert main(["--answers", str(EXAMPLE), "--total-priority", "--top", "1"]) == 0
    one = float(capsys.readouterr().out)
    assert main(["--answers", str(EXAMPLE), "--total-priority"]) == 0
    everything = float(capsys.readouterr().out)
    assert one <= everything
