# JustHandled Labs agent skills

Focused, inspectable skills for Claude Code and other agents that read the open `SKILL.md` standard. Each skill handles one repeatable job. Read-only by default; preview before write.

[![skills.sh installs](https://skills.sh/b/justhandledlabs/skills)](https://skills.sh/justhandledlabs/skills)

[Install README Generator from Agent-Skills.md](https://agent-skills.md/skills/justhandledlabs/skills/readme-generator-free)

**[Browse the complete skill catalog](https://justhandledlabs.com/skills/?utm_source=github&utm_medium=repository&utm_campaign=free_skills)** · [Agent-readable catalog](https://justhandledlabs.com/llms.txt) · [About JustHandled Labs](https://justhandledlabs.com/)

## Start with the risk, not the catalog

- Installing community skills? Use the [Skill Injection Scanner](https://justhandledlabs.com/skills/skill-injection-scanner/?utm_source=github&utm_medium=repository&utm_campaign=skill_security) to inspect hidden instructions, obfuscation, secret exfiltration, unsafe commands, and excessive permissions without executing the package.
- Shipping agent-written code? Use the [AI Code Verification Gate](https://justhandledlabs.com/skills/ai-code-verification-gate/?utm_source=github&utm_medium=repository&utm_campaign=code_verification) to require evidence before generated code is accepted.
- GitHub Actions failed? Use the [first-error CI diagnosis guide](https://justhandledlabs.com/guides/fix-github-actions-failed-workflow/?utm_source=github&utm_medium=repository&utm_campaign=ci_failure_guide) to isolate the first failing job and step, check the matching workflow and repository state, and verify one bounded fix.
- Local app won't start? Use the [environment-first startup checklist](https://justhandledlabs.com/guides/debug-app-wont-run-locally/?utm_source=github&utm_medium=repository&utm_campaign=env_setup_guide) to check runtimes, dependencies, environment-variable names, ports, and services before changing code, then install `env-doctor-free` below.
- Automating a smaller developer chore? Start with one of the free skills below.

## Install

### Claude Code

Add the marketplace once:

```
/plugin marketplace add justhandledlabs/skills
```

Then add the skills you want, for example:

```
/plugin install readme-generator-free@justhandledlabs-skills
```

Or just run `/plugin` to browse and pick.

### Other `SKILL.md` agents

Portable packages live in the conventional top-level `skills/<skill-name>/` directory so registries and compatible agents can discover the portable skills from one repository URL.

The live domain publishes a standards-based well-known discovery manifest. Preview the domain-published free skills without installing them:

```
npx skills add https://justhandledlabs.com --list
```

Install from the same domain by dropping `--list`. The [Agent Skills 0.2.0 discovery manifest](https://justhandledlabs.com/.well-known/agent-skills/index.json?utm_source=github&utm_medium=repository&utm_campaign=agent_discovery) includes immutable source URLs and SHA-256 integrity values.

Installers that accept a GitHub source can still use:

```
npx skills add https://github.com/justhandledlabs/skills
```

You can also point an installer at one exact folder, such as `skills/readme-generator-free/`, or copy the complete folder into the skills directory documented by your agent. Keep bundled `scripts/` and `references/` files beside `SKILL.md`.

The matching `plugins/<skill-name>/skills/<skill-name>/` paths are retained for Claude Code marketplace compatibility. A repository check prevents the portable packages and plugin copies from drifting apart.

Inspect the source before installation. Skills are instructions with access to whatever tools and permissions you give the agent.

## The skills

| Skill | What it does |
| --- | --- |
| google-connected-apps-preflight-gate | Run twelve source-linked checks across an MCP endpoint, verification token, OAuth metadata, tools, listing assets, legal links, and category coverage before Connected Console entry. |
| package-manifest-check | Compare a downloaded ZIP against trusted file hashes; [versioned release and manifest](https://github.com/justhandledlabs/skills/releases/tag/package-manifest-check-v1.0.0). |
| readme-generator-free | Draft README instructions from repository evidence without claiming unverified builds or badges. |
| env-doctor-free | Diagnose startup issues without changing the environment or exposing secret values. |
| git-commit-writer-free | Write conventional commit messages from your staged changes, then use the [diff-grounded PR description guide](https://justhandledlabs.com/guides/write-pull-request-description-from-git-diff/?utm_source=github&utm_medium=repository&utm_campaign=pr_description_guide) for the reviewer handoff. |
| env-example-generator | Turn a .env into a shareable .env.example with values stripped. |
| license-picker | Preview a user-selected license template. Some templates are abbreviated notices, not full licenses. |
| markdown-table-formatter | Preview simple outer-pipe Markdown tables or convert rectangular CSV/TSV. Check the result before writing. |
| robots-sitemap-validator | Check local robots.txt and sitemap files for crawl issues and unexamined references. No live fetching. |
| todo-fixme-extractor | Inventory markers in supported comments. Requires Python 3.11+; non-Python languages need additional parsers. Reports incomplete coverage. |
| lead-enricher-free | Build a B2B lead profile from a company URL or name. |
| outreach-writer-free | Write a personalized B2B cold email from a lead profile. |
| pipeline-reporter-free | Turn a CRM CSV export into a pipeline report; use the [evidence-led champion mapping guide](https://justhandledlabs.com/guides/identify-sales-champion-from-stakeholder-list/?utm_source=github&utm_medium=repository&utm_campaign=sales_champion_guide) when an account needs stakeholder prioritization. |
| ubrowser-setup-validator | Install or diagnose the independent uBrowser MCP runtime, verify its pinned revision and 11-tool surface, and return READY or REVIEW evidence. |

## Paid editions and the full catalog

Several free skills have deeper paid editions. The full catalog contains focused packages across agent security, verification, DevOps, model resilience, handoffs, writing, sales, and creator workflows.

**[Find the skill for your bottleneck](https://justhandledlabs.com/skills/?utm_source=github&utm_medium=repository&utm_campaign=free_skills)**

## License

MIT. See LICENSE.md. The skills here are free to use and adapt.
