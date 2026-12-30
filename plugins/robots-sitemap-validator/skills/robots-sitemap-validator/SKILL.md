---
name: robots-sitemap-validator
description: Check robots.txt and sitemap.xml for crawl-blocking mistakes. Use when the user says "check my robots.txt", "validate my sitemap", or "is my site crawlable".
license: MIT
metadata:
  author: JustHandled Labs
  version: 1.0.3
  price: $0
  credits: "0"
  triggers: "check my robots.txt; validate my sitemap; is my site crawlable"
---

# Robots Sitemap Validator

## Local helper requirements

The bundled Python helper requires permission to execute local code, not just read the instructions. Its synthetic fixture suite was checked on Windows with Python 3.13.12 and third-party packages disabled, including Python subprocesses. No pip installation is needed for these tested helper paths. The oldest supported Python version and other host/runtime combinations have not been verified; this is not a blanket compatibility claim.

Detect common local robots.txt and sitemap.xml mistakes that can hurt crawling. This detector does not fetch, submit, or change live sites.

## Workflow

1. Run scripts/scan_robots_sitemap.py with a folder, files, or --stdin.
2. Review findings by rule id, severity, file, and line.
3. Treat missing sibling sitemap files as review flags when robots.txt references them.
4. Review missing, unreadable and skipped paths. Zero scanned files is not a clean result. Files must be UTF-8; recognized filenames are robots.txt and sitemap*.xml. XML-looking stdin is checked as a sitemap, not robots directives.
5. Exit code 2 means input coverage is incomplete (including no supported input); exit code 0 means the scan completed, not that findings are absent. Inspect the report. Directory scans prune common dependency/build folders; an explicitly supplied root is still examined.

## Limits

This is a local heuristic check, not full sitemap schema validation or a crawler simulator. Root Disallow findings require review of user-agent groups and Allow exceptions; they do not prove every crawler is blocked. No URL is fetched, and a missing local sibling does not prove a hosted sitemap is missing. XML findings use line 1 except parse errors; they do not provide exact element line locations. Namespace-specific extension validation, live indexing and effective crawler access remain outside scope.

Core XML checks distinguish direct url/loc or sitemap/loc entries from extension elements, and flag missing/unsupported namespaces. Consult [the rule checklist](references/audit-checklist.md) for coverage and [remediation guidance](references/remediation-snippets.md) before proposing edits. No automatic crawler-policy changes are authorized.

Referenced sitemap coverage is reported separately in `unexamined_sitemaps` and RSV012. References in a local robots file are compared to same-folder basenames actually examined in this run. Compressed or differently named files are not decoded automatically. Unexamined references cause exit code 2. Scanning robots.txt alone, or source files whose sitemap is generated only during deployment, can therefore report incomplete coverage even when the hosted sitemap works. Review the generated deploy output locally; this result does not establish a hosted failure. Stdin references cannot be mapped to a local folder. The sibling heuristic does not establish URL-to-deployment-path identity.

URL checking requires a scheme and host; it does not enforce HTTP(S)-only policy. Mixed foreign-namespace entries and extension values are not validated. Review these explicitly rather than treating zero findings as full schema validation.

## Guardrails

- Read local files or stdin only.
- Do not fetch live URLs or submit sitemaps.
- Do not modify robots.txt or sitemap files.

## Verification

Run tests/test_robots_sitemap.py. Synthetic cases are created inline by the suite; no separate fixture files are required.

## Licence

This package is licensed under the MIT License. See [LICENSE.md](LICENSE.md) for the copyright and permission notice; retain that notice as the licence requires.
