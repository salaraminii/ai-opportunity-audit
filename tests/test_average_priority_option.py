"""Tests for the --average-priority option and average_priority()."""

from pathlib import Path

from aiaudit.catalog import parse_catalog
from aiaudit.cli import load_answers, main
from aiaudit.scoring import ScoredOpportunity, average_priority, score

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


def test_average_of_no_results_is_zero():
    assert average_priority([]) == 0.0


def test_average_divides_the_total_by_the_count():
    # Priorities are 4.0 (impact 4, effort 1) and 1.0 (impact 2, effort 2).
    results = [make_result(4, 1), make_result(2, 2)]
    assert average_priority(results) == 2.5


def test_average_is_rounded_to_two_decimals():
    # Priorities are 1.0, 1.0 and 0.67 (impact 2, effort 3).
    results = [make_result(1, 1), make_result(1, 1), make_result(2, 3)]
    assert average_priority(results) == 0.89


def test_average_priority_option_prints_one_number_and_no_report(capsys):
    assert main(["--answers", str(EXAMPLE), "--average-priority"]) == 0
    out = capsys.readouterr().out
    assert out.count("\n") == 1
    assert "#" not in out
    float(out)


def test_average_priority_option_matches_the_filtered_results(capsys):
    assert main(["--answers", str(EXAMPLE), "--average-priority", "--top", "1"]) == 0
    top_only = float(capsys.readouterr().out)
    assert main(["--answers", str(EXAMPLE), "--average-priority"]) == 0
    everything = float(capsys.readouterr().out)
    assert top_only >= everything


def test_average_priority_option_prints_zero_when_filters_leave_none(capsys):
    assert main(
        ["--answers", str(EXAMPLE), "--average-priority", "--min-priority", "999"]
    ) == 0
    assert capsys.readouterr().out == "0.00\n"


def test_average_priority_option_matches_scored_results(capsys):
    _, answers, weights, industry = load_answers(EXAMPLE)
    expected = average_priority(score(answers, weights, industry))
    assert main(["--answers", str(EXAMPLE), "--average-priority"]) == 0
    assert float(capsys.readouterr().out) == expected


def test_average_priority_option_wins_over_report_output(capsys, tmp_path):
    target = tmp_path / "report.md"
    assert main(
        ["--answers", str(EXAMPLE), "--average-priority", "--out", str(target)]
    ) == 0
    assert not target.exists()
    assert capsys.readouterr().out.count("\n") == 1
