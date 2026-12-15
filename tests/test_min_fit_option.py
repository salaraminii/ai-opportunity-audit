"""Tests for the --min-fit option that hides opportunities with a low fit."""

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


def test_min_fit_zero_keeps_every_opportunity(capsys):
    total = printed_count(capsys, [])
    assert printed_count(capsys, ["--min-fit", "0"]) == total


@pytest.mark.parametrize("threshold", [0.5, 0.75, 1])
def test_min_fit_keeps_only_opportunities_at_or_above_the_number(capsys, threshold):
    fits = unfiltered_fits(capsys)
    expected = sum(1 for f in fits if f >= threshold)
    assert printed_count(capsys, ["--min-fit", str(threshold)]) == f"{expected}\n"


def test_min_fit_keeps_an_opportunity_exactly_at_the_number(capsys):
    fits = unfiltered_fits(capsys)
    lowest = min(fits)
    assert printed_count(capsys, ["--min-fit", f"{lowest:g}"]) == f"{len(fits)}\n"


@pytest.mark.parametrize("text", ["-0.1", "1.5"])
def test_min_fit_rejects_a_number_outside_zero_to_one(capsys, text):
    with pytest.raises(SystemExit) as err:
        main(["--answers", str(EXAMPLE), "--min-fit", text])
    assert err.value.code == 2
    assert "must be from 0 to 1" in capsys.readouterr().err


def test_min_fit_rejects_text(capsys):
    with pytest.raises(SystemExit) as err:
        main(["--answers", str(EXAMPLE), "--min-fit", "good"])
    assert err.value.code == 2
    assert "is not a number" in capsys.readouterr().err


def test_min_fit_warns_when_it_hides_every_opportunity(capsys):
    assert main(["--answers", str(EXAMPLE), "--format", "csv"]) == 0
    rows = list(csv.DictReader(io.StringIO(capsys.readouterr().out)))
    partial = next(r for r in rows if float(r["fit"]) < 1)
    args = [
        "--answers",
        str(EXAMPLE),
        "--include",
        partial["key"],
        "--min-fit",
        "1",
        "--format",
        "csv",
    ]
    assert main(args) == 0
    err = capsys.readouterr().err
    assert "no opportunity is left" in err
    assert "--min-fit" in err
