"""Tests for the --max-fit option that hides opportunities with a high fit."""

import csv
import io
from pathlib import Path

import pytest

from aiaudit.cli import main

ROOT = Path(__file__).resolve().parent.parent
EXAMPLE = ROOT / "examples" / "bakery.json"


def unfiltered_fits(capsys) -> list[float]:
    """Return the fit of each opportunity that the audit shows without filters."""
    assert main(["--answers", str(EXAMPLE), "--format", "csv"]) == 0
    rows = list(csv.DictReader(io.StringIO(capsys.readouterr().out)))
    return [float(r["fit"]) for r in rows]


def printed_count(capsys, extra: list[str]) -> str:
    assert main(["--answers", str(EXAMPLE), "--count", *extra]) == 0
    return capsys.readouterr().out


def test_max_fit_one_keeps_every_opportunity(capsys):
    total = printed_count(capsys, [])
    assert printed_count(capsys, ["--max-fit", "1"]) == total


@pytest.mark.parametrize("threshold", [0.5, 0.75, 0.9])
def test_max_fit_keeps_only_opportunities_at_or_below_the_number(capsys, threshold):
    fits = unfiltered_fits(capsys)
    expected = sum(1 for f in fits if f <= threshold)
    assert printed_count(capsys, ["--max-fit", str(threshold)]) == f"{expected}\n"


def test_max_fit_combines_with_min_fit(capsys):
    fits = unfiltered_fits(capsys)
    expected = sum(1 for f in fits if 0.5 <= f <= 0.9)
    args = ["--min-fit", "0.5", "--max-fit", "0.9"]
    assert printed_count(capsys, args) == f"{expected}\n"


@pytest.mark.parametrize("text", ["-0.1", "1.1", "2"])
def test_max_fit_rejects_a_number_outside_zero_to_one(capsys, text):
    with pytest.raises(SystemExit) as err:
        main(["--answers", str(EXAMPLE), "--max-fit", text])
    assert err.value.code == 2
    assert "must be from 0 to 1" in capsys.readouterr().err


def test_max_fit_rejects_text(capsys):
    with pytest.raises(SystemExit) as err:
        main(["--answers", str(EXAMPLE), "--max-fit", "high"])
    assert err.value.code == 2
    assert "is not a number" in capsys.readouterr().err


def test_max_fit_warns_when_it_hides_every_opportunity(capsys):
    args = ["--answers", str(EXAMPLE), "--max-fit", "0", "--format", "csv"]
    fits = unfiltered_fits(capsys)
    assert all(f > 0 for f in fits)
    assert main(args) == 0
    err = capsys.readouterr().err
    assert "no opportunity is left" in err
    assert "--max-fit" in err
