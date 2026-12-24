"""Tests for the --max-priority option that hides opportunities with a high priority."""

import csv
import io
from pathlib import Path

import pytest

from aiaudit.cli import main

ROOT = Path(__file__).resolve().parent.parent
EXAMPLE = ROOT / "examples" / "bakery.json"


def csv_rows(capsys, extra: list[str]) -> list[dict[str, str]]:
    assert main(["--answers", str(EXAMPLE), "--format", "csv", *extra]) == 0
    return list(csv.DictReader(io.StringIO(capsys.readouterr().out)))


def printed_count(capsys, extra: list[str]) -> str:
    assert main(["--answers", str(EXAMPLE), "--count", *extra]) == 0
    return capsys.readouterr().out


def unfiltered_priorities(capsys) -> list[float]:
    return [float(r["priority"]) for r in csv_rows(capsys, [])]


def test_max_priority_hides_high_priority_opportunities(capsys):
    priorities = unfiltered_priorities(capsys)
    threshold = sorted(priorities)[len(priorities) // 2]
    expected = sum(1 for p in priorities if p <= threshold)
    assert printed_count(capsys, ["--max-priority", str(threshold)]) == f"{expected}\n"


def test_max_priority_keeps_only_opportunities_at_or_below_the_number(capsys):
    rows = csv_rows(capsys, ["--max-priority", "4"])
    assert rows
    assert all(float(r["priority"]) <= 4 for r in rows)


def test_max_priority_zero_hides_every_opportunity(capsys):
    assert printed_count(capsys, ["--max-priority", "0"]) == "0\n"


def test_max_priority_above_every_priority_keeps_all(capsys):
    priorities = unfiltered_priorities(capsys)
    assert printed_count(capsys, ["--max-priority", "1000"]) == f"{len(priorities)}\n"


def test_min_and_max_priority_together_keep_a_band(capsys):
    rows = csv_rows(capsys, ["--min-priority", "3", "--max-priority", "5"])
    assert all(3 <= float(r["priority"]) <= 5 for r in rows)


def test_max_priority_rejects_a_negative_number(capsys):
    with pytest.raises(SystemExit) as info:
        main(["--answers", str(EXAMPLE), "--max-priority", "-1"])
    assert info.value.code == 2
    assert "--max-priority" not in capsys.readouterr().out


def test_max_priority_rejects_text(capsys):
    with pytest.raises(SystemExit) as info:
        main(["--answers", str(EXAMPLE), "--max-priority", "high"])
    assert info.value.code == 2
    assert "'high' is not a number" in capsys.readouterr().err


def test_max_priority_hint_is_printed_when_it_hides_everything(capsys):
    assert main(["--answers", str(EXAMPLE), "--max-priority", "0"]) == 0
    assert "Try a higher --max-priority." in capsys.readouterr().err
