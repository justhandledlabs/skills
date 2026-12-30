---
name: markdown-table-formatter
description: Align rectangular Markdown tables with outer pipes, or convert comma/tab-delimited data to a Markdown table. Leaves unsupported table shapes unchanged; review output before writing.
license: MIT
metadata:
  author: JustHandled Labs
  version: 1.0.1
  price: $0
  credits: "0"
  triggers: "align a rectangular outer-pipe table; csv to markdown table"
---

# Markdown Table Formatter

Format rectangular, outer-pipe Markdown tables and convert CSV or TSV into a Markdown table. Review output before writing. CSV fields become literal text: markup characters are encoded and cell line breaks become HTML br elements.

## Workflow

1. Run scripts/format_markdown_table.py with a Markdown file or stdin.
2. Use --from-csv for CSV or TSV input.
3. Review stdout.
4. Back up the original before using --write and --force. In CSV mode this replaces the CSV file with Markdown without changing its filename; prefer stdout to retain the CSV source.

## Guardrails

- Preserve authored Markdown inside recognized table cells. Do not treat CSV values as Markdown or executable HTML.
- Do not overwrite files without --force.
- Do not fetch remote input.

## Verification

Run python -B tests/test_markdown_table.py from this package folder. These bounded smoke tests check pipe boundaries, code-fence preservation, CSV escaping and simple output. They do not prove compatibility with every Markdown renderer.

## Limits

Tables inside recognized lists and blockquotes are conservatively skipped. If a fence-like run of three or more backticks or tildes occurs while a list or blockquote context is active (including its marker line), the entire remaining document is preserved unchanged. This may leave valid later top-level tables unformatted, including when the run is inline text. The formatter does not guess where an ambiguous container ends. Format a separately extracted top-level table when needed. This is deliberate preservation, not full nested-Markdown support.

Requires Python 3.10+ and the bundled script. No network access or third-party runtime dependency. Rectangular tables with outer pipes are formatted; ragged tables, mismatched separators, indented code and recognized fenced code are left unchanged. This is not a complete Markdown parser: nested containers, raw HTML blocks and uncommon syntax need manual review. CSV requires a header, a data row and consistent column counts. CSV output uses entities and HTML br elements; renderer sanitization and display rules may differ. Cell CRLF/CR line breaks normalize to LF before conversion. A successful exit does not prove that a table was found or that the output is safe to overwrite without review.

## Licence

This package is licensed under the MIT License. See [LICENSE.md](LICENSE.md) for the copyright and permission notice; retain that notice as the licence requires.
