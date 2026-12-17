# Frequently asked questions

This page answers common questions about the audit tool.
For full details, see the other pages in `docs/`.

## Do I need to know Python to use the tool?

No. You can run the tool from a terminal. You must install Python 3.10 or later.
Use `pip install .` in the project folder to install the `aiaudit` command.

## Where do the answers come from?

The answers come from one of three sources:

- A JSON file that you pass with `--answers FILE`.
- Standard input, when you use `--answers -`.
- Questions that the tool asks you in the terminal, when you use `--interactive`.

Use `--template` to print an answers file with every question key.
See [docs/interview.md](interview.md) for how to ask the questions.

## What happens to a question that I leave out?

The tool counts a missing answer as "no". It prints a warning on standard error.
Use `--quiet` to hide the warning. Errors are still printed.

## Does the tool send my data anywhere?

No. The tool runs on your computer. It does not send the answers or the report to a server.
The report can still contain personal data if your answers do. Read the GDPR notes in
[docs/catalog.md](catalog.md) before you share a report.

## Why does an opportunity have a low score?

The score depends on fit, impact, effort and the weight of the area.
Read [docs/scoring.md](scoring.md) for the exact rules.
Use `--show KEY` to see the details of one opportunity.

## Why does my filter hide every opportunity?

Some filters are too strict for your answers. The tool then prints a warning
and a hint. Use `--count` to see how many opportunities each filter keeps.
Try a lower minimum or a higher maximum. See [docs/troubleshooting.md](troubleshooting.md).

## Can I use the report in another language?

Yes. Use `--lang sv` for Swedish or `--lang fa` for Persian.
Use `--list-languages` to see every language code.

## Which report format should I choose?

Use Markdown for a document that people can read and edit.
Use HTML for a page with a chart. Use CSV or JSON to load the priority list into
another tool. See [docs/report_formats.md](report_formats.md).

## Where do I find the meaning of a word?

See [docs/glossary.md](glossary.md). It defines the words that the audit uses,
such as fit, impact, effort and quadrant.
