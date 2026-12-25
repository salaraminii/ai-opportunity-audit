# Command-line options

This file lists the options of the `aiaudit` command.
Run `python -m aiaudit --help` to see the same list in the terminal.

Use one source of answers: `--answers FILE` or `--interactive`.
These two options cannot be used together.

## Source of answers

- `--answers FILE`: read the answers, the business name, the area
  weights and the industry from a JSON file. See the files in `examples/`.
  Use `-` as the file name to read the JSON from standard input, for example
  `cat examples/bakery.json | aiaudit --answers -`.
- `--interactive`: ask the questions in the terminal.

## Listing options

These options print a list and stop. They do not need an answers file.

- `--list-questions`: print each question key and its text.
- `--list-opportunities`: print each opportunity key, area and title.
- `--show KEY`: print the details of one opportunity: its key, area, title,
  description, risks and checks, and GDPR notes. Use `--list-opportunities`
  to see the keys. The title, description, risks and GDPR notes use the
  language of `--lang`. The labels stay in English.
- `--list-industries`: print the industry names for `--industry`.
- `--list-areas`: print the area names for `--weight`.
- `--list-languages`: print the language codes for `--lang`, with their
  English names.
- `--list-formats`: print the report format names for `--format`.
- `--list-quadrants`: print the quadrant names for `--quadrant`.
- `--list-sort-keys`: print the sort key names for `--sort`.
- `--list-cost-levels`: print the cost levels (low, medium, high) with
  their euro ranges. These are the values for `cost_per_month` in the catalog.
- `--list-weight-range`: print the lowest (`min`) and highest (`max`) weight
  for `--weight`.
- `--list-answer-scale`: print the lowest (`min`) and highest (`max`) number
  that you can use as an answer on the scale.
- `--template`: print a blank answers file with every question key set to
  false. Save it, change the answers and run it with `--answers`.

## Report options

- `--name NAME`: the business name in the report. It replaces the name in
  the answers file.
- `--out FILE`: write the report to this file. The folders of the file
  are made if they do not exist. Without this option, the report is printed.
- `--format {markdown,html,csv,json}`: the report format. The default is
  markdown. The csv and json formats give only the priority list.
- `--lang {en,sv,fa}`: the language of the headings and labels. The default
  is en. The csv format does not use this option.

## Scoring options

- `--weight AREA=NUMBER`: make an area more or less important, for example
  `--weight customer_support=2`. Use this option more than one time for
  more areas. A value here replaces the same value in the answers file.
- `--industry NAME`: show only the opportunities for this industry. It
  replaces the industry in the answers file.
- `--sort KEY`: sort the opportunities by `priority` (the default), `impact`,
  `fit` or `hours` (highest first), or by `effort` (lowest first). `hours` sorts
  by the hours saved per week. An opportunity with no estimate counts as zero
  hours. The sort runs after
  the filters and before `--top`.
- `--reverse`: reverse the order that `--sort` gives. For example,
  `--sort effort --reverse` puts the highest effort first.
- `--top NUMBER`: show only the NUMBER opportunities with the highest
  priority. The number must be 1 or more. The default is to show all
  opportunities that fit.
- `--bottom NUMBER`: show only the last NUMBER opportunities in the order that
  `--sort` gives. For example, with the default sort, `--bottom 3` shows the
  three lowest-priority opportunities. The number must be 1 or more. It runs
  after `--top`. If the number is more than the opportunities left, all of them
  are shown. The default is to show all opportunities that fit.
- `--min-priority NUMBER`: hide the opportunities with a priority below
  NUMBER. The number must be 0 or more. The default is to hide none.
  It runs before `--top`.
  If the filters hide every opportunity, a warning is printed.
- `--max-priority NUMBER`: hide the opportunities with a priority above
  NUMBER. The number must be 0 or more. The default is to hide none.
  It runs before `--top`.
  If the filters hide every opportunity, a warning is printed.
- `--max-cost LEVEL`: hide the opportunities with a higher cost level than
  LEVEL. The levels are `low`, `medium` and `high`, from the cheapest to the
  most expensive. For example, `--max-cost medium` hides the `high` ones. An
  opportunity with no cost estimate is kept. Use `--list-cost-levels` to see the
  ranges. The default is to hide none. It runs before `--top`.
- `--min-cost LEVEL`: hide the opportunities with a lower cost level than
  LEVEL. The levels are the same as for `--max-cost`. For example,
  `--min-cost medium` hides the `low` ones. An opportunity with no cost estimate
  is hidden, because its cost is not known. The default is to hide none. It
  runs before `--top`.
- `--min-hours NUMBER`: hide the opportunities that save fewer hours per week
  than NUMBER. The check uses the highest hours estimate, after the fit is
  applied. An opportunity with no estimate counts as zero hours. The number
  must be 0 or more. The default is to hide none. It runs before `--top`.
  See `--sort hours`.
- `--max-hours NUMBER`: hide the opportunities that save more hours per week
  than NUMBER. The check uses the highest hours estimate, the same as
  `--min-hours`. An opportunity with no estimate counts as zero hours, so it is
  kept when NUMBER is 0 or more. The number must be 0 or more. The default is
  to hide none. It runs before `--top`.
- `--min-impact NUMBER`: hide the opportunities with an impact below this
  number. The impact is a whole number from 1 to 5. The number must be a whole
  number from 1 to 5. The default is to hide none. It runs before `--top`.
- `--max-impact NUMBER`: hide the opportunities with an impact above this
  number. The impact is a whole number from 1 to 5. The number must be a whole
  number from 1 to 5. For example, `--max-impact 2` shows only the low-impact
  opportunities. The default is to hide none. It runs before `--top`.
- `--min-fit NUMBER`: hide the opportunities with a fit below this number. The
  fit is a number from 0 to 1 that shows how well the answers match the
  opportunity. The number must be from 0 to 1. The default is to hide none. It
  runs before `--top`. See `docs/scoring.md`.
- `--max-fit NUMBER`: hide the opportunities with a fit above this number. The
  fit is a number from 0 to 1, as for `--min-fit`. The number must be from 0 to
  1. For example, `--max-fit 0.5` shows only the opportunities that fit the
  answers less well. The default is to hide none. It runs before `--top`.
- `--max-effort NUMBER`: hide the opportunities with an effort above this
  number. The effort is a whole number from 1 to 5, where 1 is the least work.
  The number must be a whole number from 1 to 5. For example, `--max-effort 2`
  shows only the opportunities that need little work. The default is to hide
  none. It runs before `--top`. See `docs/scoring.md`.
- `--min-effort NUMBER`: hide the opportunities with an effort below this
  number. The number must be a whole number from 1 to 5. For example,
  `--min-effort 4` shows only the opportunities that need a lot of work. The
  default is to hide none. It runs before `--top`. See `docs/scoring.md`.
- `--exclude KEY`: hide the opportunity with this key, for example
  `--exclude support_faq_assistant`. Use `--list-opportunities` to see the keys.
  Use this option more than one time for more opportunities. The default is
  to hide none. It runs before `--min-priority` and `--top`.
- `--include KEY`: show only the opportunity with this key, for example
  `--include support_faq_assistant`. Use this option more than one time for
  more opportunities. The default is to show all of them. It runs before
  `--exclude`, `--quadrant`, `--area`, `--min-priority` and `--top`.
- `--quadrant NAME`: show only the opportunities in this quadrant. The names
  are `quick win`, `strategic project`, `small improvement` and `not now`.
  Use quotation marks for a name with a space, for example
  `--quadrant "quick win"`. The default is to show all quadrants. It runs
  before `--min-priority` and `--top`. See [scoring](scoring.md#quadrant).
- `--area NAME`: show only the opportunities in this area, for example
  `--area support`. Use `--list-areas` to see the names. The default is to show
  all areas. It runs after `--quadrant` and before `--min-priority` and `--top`.
- `--count`: print only the number of opportunities that the filters leave,
  for example `3`. No report is made, so `--format` and `--out` are not used.
  It counts after all the filters and `--top`. Use it in a script.
- `--total-hours`: print only the total hours saved per week for the
  opportunities that the filters leave, for example `3-5`. A single number
  is shown when the low and high totals are the same. No report is made.
  It counts after all the filters and `--top`. If `--count` is also used,
  only the count is printed.
- `--average-hours`: print only the average hours saved per week for each
  opportunity that the filters leave, for example `1.5-2.5`. The total is
  divided by the number of opportunities that are left. An opportunity
  that has no estimate counts as zero. If the filters leave none, `0` is
  printed. No report is made. If `--count` or `--total-hours` is also used,
  only that output is printed.
- `--total-priority`: print only the total priority for the opportunities
  that the filters leave, for example `12.50`. The number has two decimal
  places. If the filters leave none, `0.00` is printed. No report is made.
  If `--count`, `--total-hours`, `--average-hours` or `--average-priority`
  is also used, only that output is printed.
- `--average-priority`: print only the average priority for each opportunity
  that the filters leave, for example `4.25`. The total is divided by the
  number of opportunities that are left. The number has two decimal places.
  If the filters leave none, `0.00` is printed. No report is made. If
  `--count`, `--total-hours` or `--average-hours` is also used, only that
  output is printed.
- `--quadrant-counts`: print one line for each quadrant with the number of
  opportunities that the filters leave, for example `quick win: 2`. Every
  quadrant is printed, even when its number is `0`. No report is made. If
  `--count`, `--total-hours` or `--average-hours` is also used, only that
  output is printed.
- `--cost-counts`: print one line for each cost level (`low`, `medium`, `high`)
  with the number of opportunities that the filters leave, and one line
  `no estimate` for the opportunities with no cost estimate. Every line is
  printed, even when its number is `0`. The numbers add up to the `--count`
  value. No report is made. If `--count`, `--total-hours`, `--average-hours`
  or `--quadrant-counts` is also used, only that output is printed.
- `--area-counts`: print one line for each area with the number of
  opportunities that the filters leave, for example `sales: 3`. Every area
  is printed, even when its number is `0`. No report is made. If `--count`,
  `--total-hours`, `--average-hours`, `--quadrant-counts` or `--cost-counts`
  is also used, only that output is printed.

## Other options

- `--quiet`: do not print warnings. For example, the warning about
  questions that the answers file leaves out is not shown. Errors are
  still printed.
- `--version`: print the version of the toolkit.
- `-h` or `--help`: print the help text.

## Exit codes

The command ends with one of these exit codes:

- `0`: the command worked. The report was printed or written, or a list
  option printed its list.
- `2`: the command did not work. This includes a wrong option, a value
  that is not allowed, an answers file that cannot be read or is not
  valid, and a report file that cannot be written.

Errors go to the terminal (stderr). Warnings also go to stderr.
