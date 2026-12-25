# Roadmap

This file is the work list. Do one task at a time. Mark a task as done
with `[x]` in the same commit as the change. Add new tasks when you find them.

## Core

- [x] Opportunity catalog (12 opportunities, 6 areas)
- [x] Yes/no question bank
- [x] Scoring: fit, impact, effort, priority, quadrant
- [x] Markdown report
- [x] CLI with JSON input and interactive mode
- [x] Add `pyproject.toml` so users can install with `pip install .`
- [x] Add an `aiaudit` console script entry point
- [x] Load the catalog from a JSON data file, not from Python code
- [x] Add weights per area (for example, a user can say "support is most important")
- [x] Estimate hours saved per week for each opportunity
- [x] Estimate cost per month for each opportunity (low / medium / high)
- [x] Add a "risks and checks" field to each opportunity (data privacy, human review)
- [x] Add answers with a scale (0-3) in addition to yes/no
- [x] `--list-questions` option that prints the question keys and text
- [x] `--list-opportunities` option that prints each opportunity key, area and title
- [x] `--list-industries` option that prints the industry names
- [x] `--list-areas` option that prints the area names for `--weight`
- [x] `--list-languages` option that prints the language codes for `--lang`
- [x] `--list-formats` option that prints the report format names for `--format`
- [x] `--template` option that prints a blank answers file with every question key
- [x] `--quiet` option that hides warnings (errors are still printed)
- [x] `--exclude KEY` option that hides one opportunity by key (can be repeated)
- [x] `--include KEY` option that shows only the chosen opportunities by key (can be repeated)
- [x] `--quadrant NAME` option that shows only one quadrant (quick win, strategic project, small improvement, not now)
- [x] `--list-quadrants` option that prints the quadrant names for `--quadrant`
- [x] `--area NAME` option that shows only the opportunities in one area
- [x] `--out` makes the missing folders of the output file, and prints an error if the file cannot be written
- [x] `--answers -` reads the answers JSON from standard input
- [x] `--sort KEY` option that sorts by priority, impact, fit or effort
- [x] `--list-sort-keys` option that prints the sort key names for `--sort`
- [x] `--list-cost-levels` option that prints the cost levels and their ranges
- [x] `--list-weight-range` option that prints the lowest and highest `--weight` value
- [x] `--list-answer-scale` option that prints the lowest and highest answer number
- [x] `--reverse` option that reverses the order that `--sort` gives
- [x] `--show KEY` option that prints the details of one opportunity
- [x] `--show` prints the title, description, risks and GDPR notes in the language of `--lang`
- [x] `--max-cost LEVEL` option that hides the opportunities with a higher cost level than LEVEL
- [x] `--min-hours NUMBER` option that hides the opportunities that save fewer hours per week than NUMBER
- [x] `--min-impact NUMBER` option that hides the opportunities with an impact below NUMBER
- [x] `--min-fit NUMBER` option that hides the opportunities with a fit below NUMBER
- [x] `--max-effort NUMBER` option that hides the opportunities with an effort above NUMBER (1 to 5)
- [x] `--bottom NUMBER` option that shows only the last opportunities in the `--sort` order
- [x] `--max-hours NUMBER` option that hides the opportunities that save more hours per week than NUMBER
- [x] `--min-effort NUMBER` option that hides the opportunities with an effort below NUMBER (1 to 5)
- [x] `--min-cost LEVEL` option that hides the opportunities with a lower cost level than LEVEL
- [x] `--average-hours` option that prints the average hours saved per week for the opportunities the filters leave
- [x] `--total-priority` option that prints the total priority for the opportunities the filters leave
- [x] `--average-priority` option that prints the average priority for the opportunities the filters leave
- [x] `--quadrant-counts` option that prints how many opportunities the filters leave in each quadrant
- [x] `--cost-counts` option that prints how many opportunities the filters leave at each cost level
- [x] `--area-counts` option that prints how many opportunities the filters leave in each area
- [x] `--max-impact NUMBER` option that hides the opportunities with an impact above NUMBER (1 to 5)
- [x] `--max-fit NUMBER` option that hides the opportunities with a fit above NUMBER (0 to 1)
- [x] `--max-priority NUMBER` option that hides the opportunities with a priority above NUMBER

## Catalog

- [x] Add HR opportunities (job ads, CV screening with human review)
- [x] Add e-commerce opportunities (review replies, return reasons analysis)
- [x] Add logistics opportunities (shipment status replies, customs document check)
- [x] Add an industry filter (retail, services, manufacturing, restaurant)
- [x] Add GDPR notes for opportunities that use personal data

## Reports

- [x] HTML report (`--format html`)
- [x] Impact/effort chart in the HTML report
- [x] CSV export of the priority list
- [x] JSON export of the priority list (`--format json`)
- [x] 30/60/90-day action plan section (Markdown report)
- [x] 30/60/90-day action plan section in the HTML report
- [x] `--top NUMBER` option to show only the highest-priority opportunities
- [x] `--min-priority NUMBER` option to hide the opportunities with a low priority
- [x] Report in Swedish
  - [x] Swedish headings and labels in the Markdown report (`--lang sv`)
  - [x] Swedish text for the 30/60/90-day action plan
  - [x] Swedish title and description for the opportunities in the catalog
  - [x] Swedish risks and GDPR notes for the opportunities in the catalog
  - [x] Swedish HTML report
    - [x] Swedish headings, labels and text in the HTML report
    - [x] Swedish labels inside the impact/effort chart
- [x] Report in Persian
  - [x] Persian headings, labels and plan text in the Markdown report (`--lang fa`)
  - [x] Persian title and description for the opportunities in the catalog
  - [x] Persian risks and GDPR notes for the opportunities in the catalog
  - [x] Right-to-left layout (`dir="rtl"`) in the Persian HTML report and chart

## Quality

- [x] GitHub Actions workflow: run tests on each push
- [x] Add ruff lint config and fix warnings
- [x] Add type checks with mypy
- [x] Tests for the CLI (JSON input, bad input, output file)
- [x] Test coverage above 90%
- [x] Test that every example file uses known industries, areas and questions
- [x] Warn on stderr when an answers file leaves out questions (missing answers count as no)
- [x] Warn on stderr when `--min-priority` or `--top` hides every opportunity
- [x] The empty-filter warning gives a hint only for the filters that were used (`--quadrant`, `--exclude`)
- [x] The empty-filter warning gives a hint for `--include` too
- [x] Warn on stderr when `--include` and `--exclude` name the same key
- [x] Show an error (not a traceback) when the answers file is not a JSON object or has no `answers` object
- [x] Show an error (not a traceback) when the answers file cannot be read
- [x] Test that every example file has a unique business name, not a placeholder
- [x] Test that every industry in the catalog has at least one example file

## Docs

- [x] Troubleshooting entry for `cannot write the report` (with a test)

- [x] Guide: how to run an audit interview with a business owner
- [x] Example business: restaurant
- [x] Example business: accounting firm
- [x] Example business: manufacturer
- [x] Example business: dental clinic
- [x] Example business: law firm
- [x] Example business: veterinary clinic
- [x] Example business: real estate agency
- [x] Example business: travel agency
- [x] Example business: hotel
- [x] Example business: bakery
- [x] Example business: construction firm
- [x] Example business: beauty salon
- [x] Example business: optician
- [x] Example business: pharmacy
- [x] Example business: gym
- [x] Example business: IT services firm
- [x] Example business: car repair garage
- [x] Example business: tutoring centre
- [x] Example business: bookshop
- [x] Example business: cleaning company
- [x] CHANGELOG.md
- [x] CONTRIBUTING.md
- [x] `docs/scoring.md`: the scoring rules, with a test that checks the values
- [x] `docs/cli.md`: every command-line option, with a test that checks the help text
- [x] `docs/report_formats.md`: the report formats and CSV columns, with a test that checks them
- [x] `docs/examples.md`: each example file and its industry, with a test that checks the list
- [x] `docs/catalog.md`: every catalog field, the checks and the translations, with a test that checks the fields and the example
- [x] `docs/troubleshooting.md`: each error and warning message and its fix, with a test that checks the messages
- [x] README has a documentation section that links every page in `docs/`, with a test that checks the links
- [x] `docs/cli.md` has an exit codes section (0 and 2), with a test that checks the codes
- [x] `docs/glossary.md`: the words that the audit uses, with a test that checks the terms, quadrants and cost levels
- [x] CHANGELOG.md lists every command-line option, with a test that checks the help text
- [x] `--count` option that prints how many opportunities the filters leave, without the report
- [x] `--total-hours` option that prints the total hours saved per week for the opportunities the filters leave
- [x] `--sort hours` key that sorts the opportunities by the hours saved per week
- [x] `docs/faq.md`: answers to common questions, with tests that check its links and option names
