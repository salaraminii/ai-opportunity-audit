"""Tests for a clear error when the report file cannot be written."""

from pathlib import Path

from aiaudit.cli import main

ROOT = Path(__file__).resolve().parent.parent
EXAMPLE = ROOT / "examples" / "bakery.json"


def test_report_path_inside_a_file_gives_an_error(tmp_path, capsys):
    blocker = tmp_path / "blocker"
    blocker.write_text("this is a file, not a folder", encoding="utf-8")
    target = blocker / "report.md"
    assert main(["--answers", str(EXAMPLE), "--out", str(target)]) == 2
    err = capsys.readouterr().err
    assert "Error: cannot write the report:" in err
    assert "Traceback" not in err
    assert not target.exists()
