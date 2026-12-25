"""Command-line interface.

Usage:
    python -m aiaudit --answers examples/online_shop.json
    python -m aiaudit --interactive --name "My Shop"
    python -m aiaudit --answers shop.json --weight customer_support=2
    python -m aiaudit --answers shop.json --industry retail
    python -m aiaudit --answers shop.json --format html --out report.html
    python -m aiaudit --answers shop.json --format csv --out priorities.csv
    python -m aiaudit --answers shop.json --lang sv
    python -m aiaudit --answers shop.json --top 3
    python -m aiaudit --list-questions
    python -m aiaudit --list-opportunities
    python -m aiaudit --list-industries
    python -m aiaudit --list-areas
    python -m aiaudit --list-languages
    python -m aiaudit --list-formats
    python -m aiaudit --list-quadrants
    python -m aiaudit --list-sort-keys
    python -m aiaudit --list-cost-levels
    python -m aiaudit --list-weight-range
    python -m aiaudit --list-answer-scale
    python -m aiaudit --template > my_business.json
"""

import argparse
import json
import sys
from collections.abc import Mapping
from pathlib import Path

from . import __version__
from .catalog import AREAS, CATALOG, COST_LEVELS, INDUSTRIES, by_key
from .csv_report import render_csv
from .html_report import render_html
from .i18n import DEFAULT_LANGUAGE, LANGUAGES
from .json_report import render_json
from .questions import QUESTIONS
from .report import format_hours, render_markdown
from .scoring import (
    MAX_SCALE,
    MAX_WEIGHT,
    MIN_WEIGHT,
    QUADRANTS,
    average_hours_saved,
    average_priority,
    count_by_area,
    count_by_cost,
    count_by_quadrant,
    score,
    total_hours_saved,
    total_priority,
)


def parse_interactive_answer(raw: str) -> bool | int | None:
    """Parse one typed answer.

    Accept y/yes, n/no or a number from 0 to MAX_SCALE.
    Return None if the text is not a correct answer.
    """
    raw = raw.strip().lower()
    if raw in ("y", "yes"):
        return True
    if raw in ("n", "no"):
        return False
    if raw.isdigit() and 0 <= int(raw) <= MAX_SCALE:
        return int(raw)
    return None


def ask_interactive() -> dict[str, bool | int]:
    answers: dict[str, bool | int] = {}
    for q in QUESTIONS:
        while True:
            value = parse_interactive_answer(input(f"{q.text} [y/n or 0-{MAX_SCALE}] "))
            if value is not None:
                answers[q.key] = value
                break
            print(f"Type y, n or a number from 0 to {MAX_SCALE}.")
    return answers


def load_answers(
    path: Path,
) -> tuple[str, dict[str, bool | int], dict[str, object], object]:
    """Read (business name, answers, area weights, industry) from a JSON file.

    The "area_weights" object and the "industry" name are optional.
    The industry is None if the file does not have it.
    If the path is "-", the JSON is read from standard input.
    """
    if str(path) == "-":
        # Read the whole input. A bad JSON text raises ValueError, as for a file.
        text = sys.stdin.read()
    else:
        text = path.read_text(encoding="utf-8")
    data = json.loads(text)
    if not isinstance(data, dict):
        raise ValueError("the answers file must hold a JSON object")
    if not isinstance(data.get("answers"), dict):
        raise ValueError("the answers file must have an 'answers' object")
    weights = data.get("area_weights", {})
    if not isinstance(weights, dict):
        raise ValueError("'area_weights' must be an object")
    return (
        data.get("business_name", "Unnamed business"),
        data["answers"],
        weights,
        data.get("industry"),
    )


def missing_question_keys(answers: Mapping[str, object]) -> list[str]:
    """Return the question keys that have no answer, in question order.

    A missing answer counts as "no", so the report still runs.
    The caller can warn the user about these keys.
    """
    return [q.key for q in QUESTIONS if q.key not in answers]


def parse_weight(text: str) -> tuple[str, float]:
    """Parse one "--weight AREA=NUMBER" value."""
    area, sep, number = text.partition("=")
    if not sep or not area.strip():
        raise argparse.ArgumentTypeError(f"'{text}' must have the form AREA=NUMBER")
    try:
        value = float(number)
    except ValueError:
        raise argparse.ArgumentTypeError(f"'{number}' is not a number") from None
    return area.strip(), value


def parse_top(text: str) -> int:
    """Parse one "--top NUMBER" value. The number must be 1 or more."""
    try:
        value = int(text)
    except ValueError:
        raise argparse.ArgumentTypeError(f"'{text}' is not a whole number") from None
    if value < 1:
        raise argparse.ArgumentTypeError(f"'{text}' must be 1 or more")
    return value


def parse_bottom(text: str) -> int:
    """Parse one "--bottom NUMBER" value. The number must be 1 or more."""
    try:
        value = int(text)
    except ValueError:
        raise argparse.ArgumentTypeError(f"'{text}' is not a whole number") from None
    if value < 1:
        raise argparse.ArgumentTypeError(f"'{text}' must be 1 or more")
    return value


def parse_min_priority(text: str) -> float:
    """Parse one "--min-priority NUMBER" value. The number must be 0 or more."""
    try:
        value = float(text)
    except ValueError:
        raise argparse.ArgumentTypeError(f"'{text}' is not a number") from None
    if value < 0:
        raise argparse.ArgumentTypeError(f"'{text}' must be 0 or more")
    return value


def parse_min_hours(text: str) -> float:
    """Parse one "--min-hours NUMBER" value. The number must be 0 or more."""
    try:
        value = float(text)
    except ValueError:
        raise argparse.ArgumentTypeError(f"'{text}' is not a number") from None
    if value < 0:
        raise argparse.ArgumentTypeError(f"'{text}' must be 0 or more")
    return value


def parse_min_impact(text: str) -> int:
    """Parse one "--min-impact NUMBER" value. The number must be from 1 to 5."""
    try:
        value = int(text)
    except ValueError:
        raise argparse.ArgumentTypeError(f"'{text}' is not a whole number") from None
    if not 1 <= value <= 5:
        raise argparse.ArgumentTypeError(f"'{text}' must be from 1 to 5")
    return value


def parse_max_impact(text: str) -> int:
    """Parse one "--max-impact NUMBER" value. The number must be from 1 to 5."""
    try:
        value = int(text)
    except ValueError:
        raise argparse.ArgumentTypeError(f"'{text}' is not a whole number") from None
    if not 1 <= value <= 5:
        raise argparse.ArgumentTypeError(f"'{text}' must be from 1 to 5")
    return value


def parse_min_fit(text: str) -> float:
    """Parse one "--min-fit NUMBER" value. The number must be from 0 to 1."""
    try:
        value = float(text)
    except ValueError:
        raise argparse.ArgumentTypeError(f"'{text}' is not a number") from None
    if not 0 <= value <= 1:
        raise argparse.ArgumentTypeError(f"'{text}' must be from 0 to 1")
    return value


def parse_max_fit(text: str) -> float:
    """Parse one "--max-fit NUMBER" value. The number must be from 0 to 1."""
    try:
        value = float(text)
    except ValueError:
        raise argparse.ArgumentTypeError(f"'{text}' is not a number") from None
    if not 0 <= value <= 1:
        raise argparse.ArgumentTypeError(f"'{text}' must be from 0 to 1")
    return value


def parse_max_cost(text: str) -> str:
    """Parse one "--max-cost LEVEL" value. The level must be a cost level name."""
    if text not in COST_LEVELS:
        raise argparse.ArgumentTypeError(
            f"'{text}' is not a cost level. Use --list-cost-levels to see the names"
        )
    return text


def parse_max_effort(text: str) -> int:
    """Parse one "--max-effort NUMBER" value. The number must be from 1 to 5."""
    try:
        value = int(text)
    except ValueError:
        raise argparse.ArgumentTypeError(f"'{text}' is not a whole number") from None
    if not 1 <= value <= 5:
        raise argparse.ArgumentTypeError(f"'{text}' must be from 1 to 5")
    return value


def parse_min_effort(text: str) -> int:
    """Parse one "--min-effort NUMBER" value. The number must be from 1 to 5."""
    try:
        value = int(text)
    except ValueError:
        raise argparse.ArgumentTypeError(f"'{text}' is not a whole number") from None
    if not 1 <= value <= 5:
        raise argparse.ArgumentTypeError(f"'{text}' must be from 1 to 5")
    return value


def parse_min_cost(text: str) -> str:
    """Parse one "--min-cost LEVEL" value. The level must be a cost level name."""
    if text not in COST_LEVELS:
        raise argparse.ArgumentTypeError(
            f"'{text}' is not a cost level. Use --list-cost-levels to see the names"
        )
    return text


def parse_exclude(text: str) -> str:
    """Parse one "--exclude KEY" or "--include KEY" value. The key must be an opportunity key."""
    known = {item.key for item in CATALOG}
    if text not in known:
        raise argparse.ArgumentTypeError(
            f"'{text}' is not an opportunity key. Use --list-opportunities to see the keys"
        )
    return text


# English names of the languages, in the same order as LANGUAGES.
LANGUAGE_NAMES = {"en": "English", "sv": "Swedish", "fa": "Persian"}


def list_languages() -> str:
    """Return one line for each language: its code, then its English name."""
    return "\n".join(f"{code}: {LANGUAGE_NAMES[code]}" for code in LANGUAGES)


# Report formats that you can use with --format, in the order of the help text.
FORMATS = ("markdown", "html", "csv", "json")


def list_formats() -> str:
    """Return one format name for each line, in the order of FORMATS."""
    return "\n".join(FORMATS)


# Sort orders that you can use with --sort. The first one is the default.
# Each key is a function that gives a sort key for one scored opportunity.
def _hours_order(r) -> tuple[float, float, float, str]:
    """Return a sort key that puts the most hours saved first.

    An opportunity without an hours estimate counts as zero hours.
    """
    low, high = r.hours_saved or (0.0, 0.0)
    return (-high, -low, -r.priority, r.opportunity.key)


SORT_KEYS = {
    "priority": lambda r: (-r.priority, -r.impact, r.opportunity.key),
    "impact": lambda r: (-r.impact, -r.priority, r.opportunity.key),
    "effort": lambda r: (r.effort, -r.priority, r.opportunity.key),
    "fit": lambda r: (-r.fit, -r.priority, r.opportunity.key),
    "hours": _hours_order,
}


def list_quadrants() -> str:
    """Return one quadrant name for each line, in the order of QUADRANTS."""
    return "\n".join(QUADRANTS)


def list_sort_keys() -> str:
    """Return one sort key name for each line, in the order of SORT_KEYS."""
    return "\n".join(SORT_KEYS)


def list_cost_levels() -> str:
    """Return one cost level for each line, from low to high, with its range."""
    return "\n".join(f"{level}: {cost}" for level, cost in COST_LEVELS.items())


def list_weight_range() -> str:
    """Return the lowest and the highest value that you can use with --weight."""
    return f"min: {MIN_WEIGHT:g}\nmax: {MAX_WEIGHT:g}"


def list_answer_scale() -> str:
    """Return the lowest and the highest number that you can use as an answer."""
    return f"min: 0\nmax: {MAX_SCALE}"


def list_questions() -> str:
    """Return one line for each question: its key, then its text."""
    return "\n".join(f"{q.key}: {q.text}" for q in QUESTIONS)


def list_industries() -> str:
    """Return one industry name for each line, in sorted order."""
    return "\n".join(INDUSTRIES)


def list_areas() -> str:
    """Return one area name for each line, in the order of the catalog file."""
    return "\n".join(AREAS)


def list_opportunities() -> str:
    """Return one line for each opportunity: its key, area and English title."""
    return "\n".join(f"{item.key}: {item.area}: {item.title}" for item in CATALOG)


def show_opportunity(key: str, lang: str = "en") -> str:
    """Return the details of one opportunity.

    The labels are always in English. The title, the description, the
    risks and the GDPR notes are in the language. If the catalog has no
    translation for the language, the English text is used.
    The risks and the GDPR notes are lists. A list is left out when it is empty.
    """
    item = by_key(key)
    lines = [
        f"Key: {item.key}",
        f"Area: {item.area}",
        f"Title: {item.text('title', lang)}",
        f"Description: {item.text('description', lang)}",
    ]
    risks = item.sentences("risks", lang)
    if risks:
        lines.append("Risks and checks:")
        lines.extend(f"- {text}" for text in risks)
    notes = item.sentences("gdpr_notes", lang)
    if notes:
        lines.append("GDPR notes:")
        lines.extend(f"- {text}" for text in notes)
    return "\n".join(lines)


def answers_template() -> str:
    """Return a blank answers file as JSON text.

    Every question key is set to false. Change the answers you know,
    then run the file with --answers. The business name is a placeholder.
    """
    data = {
        "business_name": "Your business name",
        "answers": {q.key: False for q in QUESTIONS},
    }
    return json.dumps(data, indent=2, ensure_ascii=False)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="aiaudit", description="Run an AI opportunity audit.")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    src = parser.add_mutually_exclusive_group()
    src.add_argument(
        "--answers", type=Path, help="JSON file with answers (use - to read it from stdin)"
    )
    src.add_argument("--interactive", action="store_true", help="Ask the questions in the terminal")
    parser.add_argument(
        "--list-questions",
        action="store_true",
        help="Print the yes/no questions with their keys and stop. "
        "Use the keys in an answers file.",
    )
    parser.add_argument(
        "--list-opportunities",
        action="store_true",
        help="Print the opportunities with their keys, areas and titles and stop.",
    )
    parser.add_argument(
        "--show",
        type=parse_exclude,
        default=None,
        metavar="KEY",
        help="Print the details of the opportunity with this key and stop. "
        "Use --list-opportunities to see the keys.",
    )
    parser.add_argument(
        "--list-industries",
        action="store_true",
        help="Print the industry names that you can use with --industry and stop.",
    )
    parser.add_argument(
        "--list-areas",
        action="store_true",
        help="Print the area names that you can use with --weight and stop.",
    )
    parser.add_argument(
        "--list-languages",
        action="store_true",
        help="Print the language codes that you can use with --lang and stop.",
    )
    parser.add_argument(
        "--list-formats",
        action="store_true",
        help="Print the report format names that you can use with --format and stop.",
    )
    parser.add_argument(
        "--list-quadrants",
        action="store_true",
        help="Print the quadrant names that you can use with --quadrant and stop.",
    )
    parser.add_argument(
        "--list-sort-keys",
        action="store_true",
        help="Print the sort key names that you can use with --sort and stop.",
    )
    parser.add_argument(
        "--list-cost-levels",
        action="store_true",
        help="Print the cost levels that a catalog entry can use for cost_per_month and stop.",
    )
    parser.add_argument(
        "--list-weight-range",
        action="store_true",
        help="Print the lowest and highest weight that you can use with --weight and stop.",
    )
    parser.add_argument(
        "--list-answer-scale",
        action="store_true",
        help="Print the lowest and highest number that you can use as an answer and stop.",
    )
    parser.add_argument("--name", default=None, help="Business name for the report")
    parser.add_argument("--out", type=Path, default=None, help="Write the report to this file")
    parser.add_argument(
        "--weight",
        action="append",
        type=parse_weight,
        default=[],
        metavar="AREA=NUMBER",
        help="Make an area more (or less) important, for example customer_support=2. "
        "You can use this option more than one time.",
    )
    parser.add_argument(
        "--industry",
        choices=INDUSTRIES,
        default=None,
        help="Show only the opportunities for this industry. "
        "This replaces the industry in the answers file.",
    )
    parser.add_argument(
        "--format",
        choices=FORMATS,
        default="markdown",
        help="Report format. The default is markdown. "
        "csv gives only the priority list, for a spreadsheet.",
    )
    parser.add_argument(
        "--template",
        action="store_true",
        help="Print a blank answers file with every question key set to false and stop. "
        "Save it, change the answers, then run it with the --answers option.",
    )
    parser.add_argument(
        "--lang",
        choices=LANGUAGES,
        default=DEFAULT_LANGUAGE,
        help="Language of the report headings and labels. The default is en. "
        "The markdown and html formats use this option. The csv format does not.",
    )
    parser.add_argument(
        "--sort",
        choices=list(SORT_KEYS),
        default="priority",
        help="Sort the opportunities by this value. "
        "priority, impact, fit and hours: highest first. effort: lowest first. "
        "The default is priority.",
    )
    parser.add_argument(
        "--reverse",
        action="store_true",
        help="Reverse the order that --sort gives. The default is off.",
    )
    parser.add_argument(
        "--top",
        type=parse_top,
        default=None,
        metavar="NUMBER",
        help="Show only the N opportunities with the highest priority. "
        "The default is to show all opportunities that fit.",
    )
    parser.add_argument(
        "--bottom",
        type=parse_bottom,
        default=None,
        metavar="NUMBER",
        help="Show only the last N opportunities in the order that --sort gives. "
        "The default is to show all opportunities that fit.",
    )
    parser.add_argument(
        "--count",
        action="store_true",
        help="Print only how many opportunities are left after the filters",
    )
    parser.add_argument(
        "--total-hours",
        action="store_true",
        help="Print only the total hours saved per week for the opportunities "
        "that are left after the filters",
    )
    parser.add_argument(
        "--average-hours",
        action="store_true",
        help="Print only the average hours saved per week for each opportunity "
        "that is left after the filters",
    )
    parser.add_argument(
        "--total-priority",
        action="store_true",
        help="Print only the total priority for the opportunities "
        "that are left after the filters",
    )
    parser.add_argument(
        "--average-priority",
        action="store_true",
        help="Print only the average priority for the opportunities "
        "that are left after the filters",
    )
    parser.add_argument(
        "--quadrant-counts",
        action="store_true",
        help="Print only how many opportunities that are left after the filters "
        "are in each quadrant, one line for each quadrant",
    )
    parser.add_argument(
        "--cost-counts",
        action="store_true",
        help="Print only how many opportunities that are left after the filters "
        "are at each cost level, one line for each level and one for no estimate",
    )
    parser.add_argument(
        "--area-counts",
        action="store_true",
        help="Print only how many opportunities that are left after the filters "
        "are in each area, one line for each area",
    )
    parser.add_argument(
        "--min-priority",
        type=parse_min_priority,
        default=None,
        metavar="NUMBER",
        help="Hide the opportunities with a priority below this number. "
        "The default is to hide none.",
    )
    parser.add_argument(
        "--max-priority",
        type=parse_min_priority,
        default=None,
        metavar="NUMBER",
        help="Hide the opportunities with a priority above this number. "
        "The default is to hide none.",
    )
    parser.add_argument(
        "--max-cost",
        type=parse_max_cost,
        default=None,
        metavar="LEVEL",
        help="Hide the opportunities with a higher cost level than LEVEL "
        "(low, medium or high). The default is to hide none.",
    )
    parser.add_argument(
        "--min-cost",
        type=parse_min_cost,
        default=None,
        metavar="LEVEL",
        help="Hide the opportunities with a lower cost level than LEVEL "
        "(low, medium or high). An opportunity with no cost estimate is hidden. "
        "The default is to hide none.",
    )
    parser.add_argument(
        "--min-fit",
        type=parse_min_fit,
        default=None,
        metavar="NUMBER",
        help="Hide the opportunities with a fit below this number (0 to 1). "
        "The default is to hide none.",
    )
    parser.add_argument(
        "--max-effort",
        type=parse_max_effort,
        default=None,
        metavar="NUMBER",
        help="Hide the opportunities with an effort above this number (1 to 5). "
        "The default is to hide none.",
    )
    parser.add_argument(
        "--min-effort",
        type=parse_min_effort,
        default=None,
        metavar="NUMBER",
        help="Hide the opportunities with an effort below this number (1 to 5). "
        "The default is to hide none.",
    )
    parser.add_argument(
        "--min-impact",
        type=parse_min_impact,
        default=None,
        metavar="NUMBER",
        help="Hide the opportunities with an impact below this number (1 to 5). "
        "The default is to hide none.",
    )
    parser.add_argument(
        "--max-impact",
        type=parse_max_impact,
        default=None,
        metavar="NUMBER",
        help="Hide the opportunities with an impact above this number (1 to 5). "
        "The default is to hide none.",
    )
    parser.add_argument(
        "--max-fit",
        type=parse_max_fit,
        default=None,
        metavar="NUMBER",
        help="Hide the opportunities with a fit above this number (0 to 1). "
        "The default is to hide none.",
    )
    parser.add_argument(
        "--min-hours",
        type=parse_min_hours,
        default=None,
        metavar="NUMBER",
        help="Hide the opportunities that save fewer hours per week than this number, "
        "using the highest estimate. The default is to hide none.",
    )
    parser.add_argument(
        "--max-hours",
        type=parse_min_hours,
        default=None,
        metavar="NUMBER",
        help="Hide the opportunities that save more hours per week than this number, "
        "using the highest estimate. The default is to hide none.",
    )
    parser.add_argument(
        "--exclude",
        type=parse_exclude,
        action="append",
        default=[],
        metavar="KEY",
        help="Hide the opportunity with this key. Use this option more than one time "
        "for more opportunities. The default is to hide none.",
    )
    parser.add_argument(
        "--include",
        type=parse_exclude,
        action="append",
        default=[],
        metavar="KEY",
        help="Show only the opportunity with this key. Use this option more than one time "
        "for more opportunities. The default is to show all of them.",
    )
    parser.add_argument(
        "--quadrant",
        choices=QUADRANTS,
        default=None,
        help="Show only the opportunities in this quadrant. The default is to show all.",
    )
    parser.add_argument(
        "--area",
        choices=AREAS,
        default=None,
        metavar="NAME",
        help="Show only the opportunities in this area. Use --list-areas to see the names. "
        "The default is to show all areas.",
    )
    parser.add_argument(
        "--quiet",
        action="store_true",
        help="Do not print warnings. Errors are still printed.",
    )
    args = parser.parse_args(argv)

    if args.list_questions:
        print(list_questions())
        return 0
    if args.list_opportunities:
        print(list_opportunities())
        return 0
    if args.show:
        print(show_opportunity(args.show, args.lang))
        return 0
    if args.list_industries:
        print(list_industries())
        return 0
    if args.list_areas:
        print(list_areas())
        return 0
    if args.list_languages:
        print(list_languages())
        return 0
    if args.list_formats:
        print(list_formats())
        return 0
    if args.list_quadrants:
        print(list_quadrants())
        return 0
    if args.list_sort_keys:
        print(list_sort_keys())
        return 0
    if args.list_cost_levels:
        print(list_cost_levels())
        return 0
    if args.list_weight_range:
        print(list_weight_range())
        return 0
    if args.list_answer_scale:
        print(list_answer_scale())
        return 0
    if args.template:
        print(answers_template())
        return 0
    if not args.answers and not args.interactive:
        parser.error("one of the arguments --answers --interactive is required")

    if not args.quiet:
        # A key in both lists is shown by --include and hidden by --exclude.
        both = sorted(set(args.include) & set(args.exclude))
        if both:
            print(
                "Warning: these keys are in both --include and --exclude, so they are hidden: "
                + ", ".join(both),
                file=sys.stderr,
            )

    weights: dict[str, object] = {}
    industry: object = None
    try:
        if args.answers:
            name, answers, weights, industry = load_answers(args.answers)
            missing = missing_question_keys(answers)
            if missing and not args.quiet:
                # Tell the user, but still make the report. Missing answers count as "no".
                print(
                    f"Warning: no answer for {len(missing)} question(s), counted as no: "
                    + ", ".join(missing),
                    file=sys.stderr,
                )
        else:
            name, answers = "Unnamed business", ask_interactive()
    except ValueError as err:
        print(f"Error: {err}", file=sys.stderr)
        return 2
    except OSError as err:
        print(f"Error: cannot read the answers file: {err}", file=sys.stderr)
        return 2
    if args.name:
        name = args.name
    # A weight on the command line replaces the same weight in the file.
    weights = {**weights, **dict(args.weight)}
    if args.industry:
        industry = args.industry

    try:
        results = score(answers, weights, industry)
    except ValueError as err:
        print(f"Error: {err}", file=sys.stderr)
        return 2

    shown_before_filters = len(results)
    if args.include:
        results = [r for r in results if r.opportunity.key in args.include]
    if args.exclude:
        results = [r for r in results if r.opportunity.key not in args.exclude]
    if args.quadrant:
        results = [r for r in results if r.quadrant == args.quadrant]
    if args.area:
        results = [r for r in results if r.opportunity.area == args.area]
    if args.min_priority is not None:
        results = [r for r in results if r.priority >= args.min_priority]
    if args.max_priority is not None:
        results = [r for r in results if r.priority <= args.max_priority]
    if args.max_cost is not None:
        # Levels are listed from low to high, so a lower index is a lower cost.
        # An opportunity with no cost estimate is kept.
        limit = list(COST_LEVELS).index(args.max_cost)
        results = [
            r
            for r in results
            if r.opportunity.cost_per_month is None
            or list(COST_LEVELS).index(r.opportunity.cost_per_month) <= limit
        ]
    if args.min_cost is not None:
        # An opportunity with no cost estimate is hidden, because its cost is unknown.
        floor = list(COST_LEVELS).index(args.min_cost)
        results = [
            r
            for r in results
            if r.opportunity.cost_per_month is not None
            and list(COST_LEVELS).index(r.opportunity.cost_per_month) >= floor
        ]
    if args.min_fit is not None:
        results = [r for r in results if r.fit >= args.min_fit]
    if args.max_fit is not None:
        results = [r for r in results if r.fit <= args.max_fit]
    if args.max_effort is not None:
        results = [r for r in results if r.effort <= args.max_effort]
    if args.min_effort is not None:
        results = [r for r in results if r.effort >= args.min_effort]
    if args.min_impact is not None:
        results = [r for r in results if r.impact >= args.min_impact]
    if args.max_impact is not None:
        results = [r for r in results if r.impact <= args.max_impact]
    if args.min_hours is not None:
        # An opportunity with no hours estimate counts as zero hours.
        results = [
            r
            for r in results
            if (r.hours_saved[1] if r.hours_saved is not None else 0) >= args.min_hours
        ]
    if args.max_hours is not None:
        # An opportunity with no hours estimate counts as zero hours.
        results = [
            r
            for r in results
            if (r.hours_saved[1] if r.hours_saved is not None else 0) <= args.max_hours
        ]
    results = sorted(results, key=SORT_KEYS[args.sort], reverse=args.reverse)
    if args.top:
        results = results[: args.top]
    if args.bottom:
        # Keep the last N of the list. A number above the list size keeps all of it.
        results = results[-args.bottom :]
    if shown_before_filters and not results and not args.quiet:
        hints = []
        if args.min_priority is not None or args.top:
            hints.append("Try a lower --min-priority or a higher --top.")
        if args.max_priority is not None:
            hints.append("Try a higher --max-priority.")
        if args.max_cost is not None:
            hints.append("Try a higher --max-cost.")
        if args.min_cost is not None:
            hints.append("Try a lower --min-cost.")
        if args.min_hours is not None:
            hints.append("Try a lower --min-hours.")
        if args.max_hours is not None:
            hints.append("Try a higher --max-hours.")
        if args.min_impact is not None:
            hints.append("Try a lower --min-impact.")
        if args.max_impact is not None:
            hints.append("Try a higher --max-impact.")
        if args.min_fit is not None:
            hints.append("Try a lower --min-fit.")
        if args.max_fit is not None:
            hints.append("Try a higher --max-fit.")
        if args.max_effort is not None:
            hints.append("Try a higher --max-effort.")
        if args.min_effort is not None:
            hints.append("Try a lower --min-effort.")
        if args.quadrant:
            hints.append("Try another --quadrant.")
        if args.area:
            hints.append("Try another --area.")
        if args.exclude:
            hints.append("Try fewer --exclude options.")
        if args.include:
            hints.append("Try more --include options.")
        print(
            "Warning: no opportunity is left after the filters. " + " ".join(hints),
            file=sys.stderr,
        )

    if args.count:
        # Print only the number, so a script can read it. No report is made.
        print(len(results))
        return 0

    if args.total_hours:
        # Print only the total hours, so a script can read it. No report is made.
        print(format_hours(total_hours_saved(results)))
        return 0

    if args.average_hours:
        # Print only the average, so a script can read it. No report is made.
        print(format_hours(average_hours_saved(results)))
        return 0

    if args.total_priority:
        # Print only the total, so a script can read it. No report is made.
        print(f"{total_priority(results):.2f}")
        return 0

    if args.average_priority:
        # Print only the average, so a script can read it. No report is made.
        print(f"{average_priority(results):.2f}")
        return 0

    if args.quadrant_counts:
        # Print one "name: number" line for each quadrant. No report is made.
        for name, number in count_by_quadrant(results).items():
            print(f"{name}: {number}")
        return 0

    if args.cost_counts:
        # Print one "level: number" line for each cost level. No report is made.
        for level, number in count_by_cost(results).items():
            print(f"{level}: {number}")
        return 0

    if args.area_counts:
        # Print one "area: number" line for each area. No report is made.
        for area, number in count_by_area(results).items():
            print(f"{area}: {number}")
        return 0

    # score() checked the industry, so it is a known name or None here.
    if args.format == "csv":
        report = render_csv(results)
    elif args.format == "json":
        report = render_json(name, results, industry=str(industry) if industry else None)
    elif args.format == "html":
        report = render_html(
            name, results, industry=str(industry) if industry else None, lang=args.lang
        )
    else:
        report = render_markdown(
            name, results, industry=str(industry) if industry else None, lang=args.lang
        )
    if args.out:
        # Make the folders of the file first, so a new folder name works.
        try:
            args.out.parent.mkdir(parents=True, exist_ok=True)
            # newline="" keeps the "\r\n" line ends of the CSV text as they are.
            args.out.write_text(report, encoding="utf-8", newline="")
        except OSError as err:
            print(f"Error: cannot write the report: {err}", file=sys.stderr)
            return 2
        print(f"Report written to {args.out}")
    else:
        print(report)
    return 0
