---
name: ubrowser-setup-validator
description: Install, validate, or diagnose the upstream uBrowser MCP runtime and its local Playwright dependencies. Use for missing server files, MCP startup failures, tool-surface checks, or a clean uBrowser setup; do not use for ordinary browser automation.
license: MIT
metadata:
  version: 1.0.0
  author: JustHandled Labs
---

# uBrowser Setup Validator

Set up or verify the upstream [Lulzx/ubrowser](https://github.com/Lulzx/ubrowser) runtime without implying that JustHandled Labs created or maintains that project.

## Route the request

- For read-only inspection, examine the manifest, lockfile and source as text. Do not run the validator. Report what you inspected and what remains untested.
- For validation, confirm permission to execute code from the selected checkout. Even without `--install` or `--probe`, the validator attempts to import Playwright from that checkout. A revision mismatch does not prevent this step.
- For installation or repair, read [references/setup.md](references/setup.md) and confirm that the user authorized the download and destination before running an install command.
- Before enabling persistent sessions, authenticated browsing, or work on sensitive sites, read [references/security.md](references/security.md).

## Validate with permission

For an approved local check, run from this skill directory:

```bash
node scripts/install-and-validate.mjs --runtime <path-to-runtime> --json
```

This checks the upstream revision, Node version, package and lock files, compiled entry point and Chromium availability. Treat `READY` as evidence only for the checks actually run.

- Add `--probe` only with permission to start the MCP server and check initialization and its tool list.
- Add `--smoke-url` only with `--probe` and explicit permission to navigate to the specified harmless HTTPS page. See [setup](references/setup.md) for the command options.

## Install or repair

Installation downloads dependencies, writes files, builds the server and runs validation. Confirm authorization for these effects, including code execution, before running:

```bash
node scripts/install-and-validate.mjs --runtime <empty-destination> --install --accept-downloads --json
```

Add `--install-browser` to download Playwright Chromium and require its executable to be present. Do not overwrite a non-empty destination or silently update an existing runtime.

## Report accurately

- Separate a successful local probe from client configuration and real-site automation.
- Never repeat the upstream `98%` claim as a general guarantee. Describe batching and compact snapshots as design choices whose savings depend on the workflow, model, page, and baseline.
- The runtime exposes 11 MCP tools. Session persistence is behavior, not a `browser_session` tool.
- Do not claim support for a client or operating system that was not tested in the current run.
- Do not treat installation, a successful probe, a marketplace view, or an owner test as buyer demand or revenue.

## Boundaries

- Use only sites and accounts the user is authorized to access.
- Do not bypass access controls, CAPTCHAs, anti-bot controls, rate limits, or site terms.
- Do not collect credentials, private data, or session material for unrelated purposes.
- Keep the upstream runtime and the JustHandled companion visibly distinct.
