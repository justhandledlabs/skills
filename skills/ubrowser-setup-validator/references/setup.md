# Setup and repair

## Requirements

- Git available on the command line.
- Node.js 18 or newer.
- Network access to GitHub and the npm registry for installation.
- Additional network access to Playwright's browser download host when Chromium is requested.
- For installation only, write permission to an empty destination chosen by the user.

## Inspect or validate an existing checkout

For a read-only review, inspect files as text and stop there. The validator can load Playwright code from the checkout even if the revision check fails. Only run it with permission to execute that code:

```bash
node scripts/install-and-validate.mjs --runtime <existing-path> --json
```

Add `--require-browser` to fail unless the locally installed Playwright package points to an existing Chromium executable.

The basic check does not test the MCP handshake. With permission to start the server, add `--probe` to check initialization and the tool list. Only if the user also authorizes browser navigation, add `--smoke-url <approved-https-url>` to that probe. Do not use a personal profile for testing; see [security guidance](security.md).

## Clean installation

Confirm permission for downloads, writes and code execution. The installer requires an empty destination. It clones the repository, checks out the pinned revision, installs locked dependencies, builds the server and runs validation:

```bash
node scripts/install-and-validate.mjs --runtime <empty-path> --install --accept-downloads --json
```

To download Chromium as part of the same authorized operation:

```bash
node scripts/install-and-validate.mjs --runtime <empty-path> --install --install-browser --accept-downloads --json
```

## MCP configuration

Only change client configuration with permission. The client can start the server using these settings:

- command: `node`
- first argument: the absolute path to `<runtime>/build/index.js`
- working directory: the runtime directory, when the client supports one

The upstream README documents this Claude Code command after installation:

```bash
claude mcp add ubrowser -- node "/absolute/path/to/ubrowser/build/index.js"
```

For other clients, translate the same command and argument into that client's local MCP configuration. Do not claim compatibility until the client can initialize the server and list its tools.

## Expected tool surface

The pinned revision exposes:

- `browser_batch`
- `browser_navigate`
- `browser_click`
- `browser_type`
- `browser_select`
- `browser_scroll`
- `browser_snapshot`
- `browser_pages`
- `browser_inspect`
- `browser_console`
- `browser_network`

There is no `browser_session` tool. Persistence is implemented through the browser profile directory.

## Updating

Do not silently pull the latest upstream revision. Evaluate a newer revision separately, rerun the protocol and browser smoke tests, compare tool schemas and security-relevant defaults, and update the pinned revision only in a new companion release.
