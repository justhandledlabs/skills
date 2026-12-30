---
name: todo-fixme-extractor
description: Inventory TODO, FIXME, HACK, XXX, BUG and OPTIMIZE markers in parsed comments, with file locations and incomplete-input reporting. Use when the user says "list the TODOs in my repo", "find tech debt comments", or "where are the FIXMEs".
license: MIT
metadata:
  author: JustHandled Labs
  version: 1.0.1
  price: $0
  credits: "0"
  triggers: "list the TODOs in my repo; find tech debt comments; where are the FIXMEs"
---

# TODO FIXME Extractor

Inventory tech-debt comments across source files. This is a detector and reporting tool, not a fixer or prioritizer.

## Workflow

Comment recognition is limited to the supported grammars and documented input handling; a clean report is not proof of complete coverage.

### Local prerequisites

- Python 3.11+; install the pinned requirements.txt in an isolated virtual environment for non-Python grammars.
- JavaScript/TypeScript/JSX/TSX require Node.js ^22.18.0 or >=24.11.0 and the package-lock.json dependencies (`npm ci --ignore-scripts`).
- Obtain permission before installing dependencies. Do not install them automatically during scanning. Python-only scanning uses the standard library.
- Source is parsed as text, never executed. No grammar downloads or network requests are part of scanning.
- Per-file JavaScript parsing has a 20-second subprocess timeout; native grammar parsing/traversal uses a shared 20-second cooperative deadline. Exceeding either marks coverage incomplete. This is not an OS-enforced CPU or memory sandbox; use a trusted isolated environment for untrusted or unusually large inputs.

Supported extensions remain .py, .js, .ts, .jsx, .tsx, .go, .java, .rb, .php, .c, .cpp, .cs, .rs and .md. Markdown code examples are excluded; actual HTML comments are included. Parser errors, missing dependencies and unreadable inputs are incomplete coverage, not clean results. Tree-sitter grammar support is version-specific; unusual/new syntax may require review.

1. Run scripts/scan_todo_fixme.py with a repo folder or files.
2. Review file, line, tag, and trimmed comment text.
3. Use per-tag counts to scope cleanup work.

## Guardrails

- Read files only.
- Do not edit code or rank work by business priority.
- Ignore dependency and build folders.

## Verification

Run both bundled suites: `python tests/test_todo_fixme.py` and `python tests/test_parser_integration.py`. The second suite includes every advertised extension and requires the pinned parser dependencies.

After installing local prerequisites, run tests/test_todo_fixme.py. Findings alone do not prove coverage: verify coverage_complete, parse_errors and exit status (2 means incomplete or output failure). Locations are one-based Unicode character columns, not visual tab-expanded columns. No compiler, runtime behavior or general code-quality claim is made.

## Licence

This package is licensed under the MIT License. See LICENSE.md in the archive or https://github.com/justhandledlabs/skills/blob/bc9a0c4267ceb171efa9a2aeb569ee27d6669096/LICENSE.md. Preserve its copyright and permission notice as required by that licence.
