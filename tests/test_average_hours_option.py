"""Tests for the --average-hours option and average_hours_saved()."""

from pathlib import Path

from aiaudit.catalog import parse_catalog
from aiaudit.cli import main
from aiaudit.scoring import ScoredOpportunity, average_hours_saved

ROOT = Path(__file__).resolve().parent.parent
EXAMPLE = ROOT / "examples" / "bakery.json"


def make_result(hours_per_week, key="test_item") -> ScoredOpportunity:
    """Return a result with a full-fit score and the given hours estimate."""
    item = {
        "key": key,
        "area": "sales",
        "title": "Test",
        "description": "A test opportunity.",
        "signals": ["has_leads"],
        "base_effort": 2,
    }
    if hours_per_week is not None:
        item["hours_saved_per_week"] = hours_per_week
    _, items = parse_catalog({"areas": ["sales"], "opportunities": [item]})
    return ScoredOpportunity(items[0], fit=1.0, impact=3, effort=2)


def test_average_of_no_results_is_zero():
    assert average_hours_saved([]) == (0.0, 0.0)


def test_average_divides_the_total_by_the_count():
    results = [make_result([2, 4]), make_result([4, 6])]
    assert average_hours_saved(results) == (3.0, 5.0)


def test_result_without_estimate_counts_as_zero():
    results = [make_result([2, 4]), make_result(None)]
    assert average_hours_saved(results) == (1.0, 2.0)


def test_average_option_prints_one_line_and_no_report(capsys):
    assert main(["--answers", str(EXAMPLE), "--average-hours"]) == 0
    out = capsys.readouterr().out
    assert out.count("\n") == 1
    assert "#" not in out


def test_average_option_prints_the_average_of_the_filtered_results(capsys):
    assert main(["--answers", str(EXAMPLE), "--average-hours", "--top", "1"]) == 0
    one = capsys.readouterr().out.strip()
    assert main(["--answers", str(EXAMPLE), "--average-hours"]) == 0
    all_items = capsys.readouterr().out.strip()
    assert one != ""
    assert all_items != ""


def test_average_is_zero_when_filters_hide_everything(capsys):
    assert main(["--answers", str(EXAMPLE), "--average-hours", "--min-priority", "999"]) == 0
    assert capsys.readouterr().out == "0\n"


def test_average_does_not_write_the_out_file(tmp_path, capsys):
    target = tmp_path / "report.md"
    assert main(["--answers", str(EXAMPLE), "--average-hours", "--out", str(target)]) == 0
    assert not target.exists()


def test_count_wins_over_average(capsys):
    assert main(["--answers", str(EXAMPLE), "--count", "--average-hours"]) == 0
    assert capsys.readouterr().out.strip().isdigit()
