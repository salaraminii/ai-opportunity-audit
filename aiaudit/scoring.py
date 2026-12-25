"""Score opportunities from audit answers.

Score rules:
- Answer: true/false or a number on a scale from 0 to 3.
  0 means "no", 1 "a little", 2 "some", 3 "a lot". true is the same as 3
  and false is the same as 0. The strength of a signal is the answer
  divided by 3 (0.0 to 1.0).
- Fit: the mean signal strength of the opportunity signals (0.0 to 1.0).
- Impact: 1 to 5. Stronger signals give more impact.
- Effort: the base effort from the catalog, 1 to 5.
- Priority: impact multiplied by the area weight, divided by effort.
  "Quick wins" have high impact and low effort.
- Area weight: optional. The default weight is 1.0. A weight of 2.0
  makes the priority of all opportunities in that area two times higher.
  The weight changes only the sort order. It does not change the type
  (quadrant) of an opportunity.
- Hours saved: the catalog range (low, high) multiplied by the fit.
  A business that has half of the signals gets half of the hours.
  This is a rough estimate. Use it to compare opportunities, not as a promise.
- Industry: optional. If you give an industry, the audit shows only the
  opportunities that apply to that industry. An opportunity with no
  industry list applies to all industries.
"""

from collections.abc import Mapping
from dataclasses import dataclass

from .catalog import AREAS, CATALOG, COST_LEVELS, INDUSTRIES, Opportunity
from .questions import keys as question_keys

MIN_FIT = 0.5
MAX_SCALE = 3
# The quadrant names, in the order of the table in docs/scoring.md.
QUADRANTS = ("quick win", "strategic project", "small improvement", "not now")
MIN_WEIGHT = 0.1
MAX_WEIGHT = 5.0


@dataclass(frozen=True)
class ScoredOpportunity:
    opportunity: Opportunity
    fit: float
    impact: int
    effort: int
    weight: float = 1.0

    @property
    def priority(self) -> float:
        return round(self.impact * self.weight / self.effort, 2)

    @property
    def hours_saved(self) -> tuple[float, float] | None:
        """Return the estimated hours saved per week as (low, high).

        Return None if the catalog has no estimate for this opportunity.
        """
        hours = self.opportunity.hours_saved_per_week
        if hours is None:
            return None
        low, high = hours
        return (round(low * self.fit, 1), round(high * self.fit, 1))

    @property
    def quadrant(self) -> str:
        high_impact = self.impact >= 3
        low_effort = self.effort <= 2
        if high_impact and low_effort:
            return "quick win"
        if high_impact:
            return "strategic project"
        if low_effort:
            return "small improvement"
        return "not now"


def total_hours_saved(results: list[ScoredOpportunity]) -> tuple[float, float]:
    """Return the sum of the hours saved per week for all results.

    Results that have no estimate add zero.
    """
    low = high = 0.0
    for r in results:
        hours = r.hours_saved
        if hours is not None:
            low += hours[0]
            high += hours[1]
    return (round(low, 1), round(high, 1))


def average_hours_saved(results: list[ScoredOpportunity]) -> tuple[float, float]:
    """Return the average hours saved per week for each result.

    The average is the total divided by the number of results.
    A result that has no estimate counts as zero.
    Return (0.0, 0.0) when there are no results.
    """
    if not results:
        return (0.0, 0.0)
    low = high = 0.0
    for r in results:
        hours = r.hours_saved
        if hours is not None:
            low += hours[0]
            high += hours[1]
    count = len(results)
    return (round(low / count, 1), round(high / count, 1))


def average_priority(results: list[ScoredOpportunity]) -> float:
    """Return the average priority of the results, rounded to 2 decimals.

    The average is the total divided by the number of results.
    Return 0.0 when there are no results.
    """
    if not results:
        return 0.0
    total = sum(r.priority for r in results)
    return round(total / len(results), 2)


def total_priority(results: list[ScoredOpportunity]) -> float:
    """Return the sum of the priorities of all results, rounded to 2 decimals.

    Return 0.0 when there are no results.
    """
    return round(sum(r.priority for r in results), 2)


def count_by_quadrant(results: list[ScoredOpportunity]) -> dict[str, int]:
    """Return how many results are in each quadrant.

    Every quadrant name is a key, in the order of QUADRANTS. A quadrant
    with no results has the count 0.
    """
    counts = {name: 0 for name in QUADRANTS}
    for r in results:
        counts[r.quadrant] += 1
    return counts


def count_by_area(results: list[ScoredOpportunity]) -> dict[str, int]:
    """Return how many results are in each area.

    Every area name is a key, in the order of AREAS. An area with no
    results has the count 0.
    """
    counts = {area: 0 for area in AREAS}
    for r in results:
        counts[r.opportunity.area] += 1
    return counts


# The label that count_by_cost() uses for an opportunity with no cost estimate.
NO_COST_LABEL = "no estimate"


def count_by_cost(results: list[ScoredOpportunity]) -> dict[str, int]:
    """Return how many results are at each cost level.

    Every cost level is a key, from low to high. The key NO_COST_LABEL
    counts the results with no cost estimate. Every key is in the dict,
    even when its count is 0.
    """
    counts = {level: 0 for level in COST_LEVELS}
    counts[NO_COST_LABEL] = 0
    for r in results:
        cost = r.opportunity.cost_per_month
        counts[cost if cost is not None else NO_COST_LABEL] += 1
    return counts


Answer = bool | int


def validate_answers(answers: Mapping[str, object]) -> None:
    """Raise ValueError if an answer key or value is not correct.

    A value must be true, false or a whole number from 0 to MAX_SCALE.
    """
    known = question_keys()
    for key, value in answers.items():
        if key not in known:
            raise ValueError(f"Unknown question key: {key}")
        if isinstance(value, bool):
            continue
        if not isinstance(value, int) or not 0 <= value <= MAX_SCALE:
            raise ValueError(
                f"Answer for {key} must be true, false or a number from 0 to {MAX_SCALE}"
            )


def signal_strength(value: object) -> float:
    """Return the strength of one answer, from 0.0 to 1.0.

    true gives 1.0. false and a missing answer give 0.0.
    A number on the scale gives the number divided by MAX_SCALE.
    """
    if isinstance(value, bool):
        return 1.0 if value else 0.0
    if isinstance(value, int):
        return value / MAX_SCALE
    return 0.0


def validate_weights(weights: Mapping[str, object]) -> dict[str, float]:
    """Check area weights and return them as floats.

    Each key must be a known area. Each value must be a number from
    MIN_WEIGHT to MAX_WEIGHT. Raise ValueError if a weight is not correct.
    """
    checked: dict[str, float] = {}
    for area, value in weights.items():
        if area not in AREAS:
            raise ValueError(f"Unknown area: {area}. Known areas: {', '.join(AREAS)}")
        # bool is a subclass of int. Do not accept true/false as a number.
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError(f"Weight for {area} must be a number")
        if not MIN_WEIGHT <= value <= MAX_WEIGHT:
            raise ValueError(
                f"Weight for {area} must be from {MIN_WEIGHT} to {MAX_WEIGHT}"
            )
        checked[area] = float(value)
    return checked


def validate_industry(industry: object) -> str | None:
    """Check an industry name and return it.

    None means "no industry filter". Raise ValueError if the name is
    not a known industry.
    """
    if industry is None:
        return None
    if not isinstance(industry, str) or industry not in INDUSTRIES:
        raise ValueError(
            f"Unknown industry: {industry}. Known industries: {', '.join(INDUSTRIES)}"
        )
    return industry


def score(
    answers: Mapping[str, Answer],
    weights: Mapping[str, object] | None = None,
    industry: object = None,
) -> list[ScoredOpportunity]:
    """Return the opportunities that fit, sorted by priority (highest first).

    Use "weights" to make some areas more important (see validate_weights).
    Use "industry" to show only the opportunities for one industry
    (see validate_industry).
    """
    validate_answers(answers)
    area_weights = validate_weights(weights or {})
    checked_industry = validate_industry(industry)
    results: list[ScoredOpportunity] = []
    for opp in CATALOG:
        if not opp.fits_industry(checked_industry):
            continue
        matched = sum(signal_strength(answers.get(s, False)) for s in opp.signals)
        fit = matched / len(opp.signals)
        if fit < MIN_FIT:
            continue
        # Round to a whole number. With only yes/no answers, "matched" is
        # already a whole number, so the result does not change.
        impact = min(5, 2 + round(matched))
        results.append(
            ScoredOpportunity(
                opportunity=opp,
                fit=round(fit, 2),
                impact=impact,
                effort=opp.base_effort,
                weight=area_weights.get(opp.area, 1.0),
            )
        )
    results.sort(key=lambda r: (-r.priority, -r.impact, r.opportunity.key))
    return results
