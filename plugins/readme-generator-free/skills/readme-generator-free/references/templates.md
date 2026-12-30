# Evidence-bound README sections

Use this reference to select language-specific sections; it is not a ready-made README to paste wholesale. Preserve existing authored material and policies. Each factual claim and command needs project evidence.

## Shared structure

Include a title and concise purpose from the manifest, source or existing documentation. Add installation, usage and API sections only to the extent supported. Explain important unknowns rather than filling them with plausible defaults.

Optional sections:
- **Badges:** actual licence identifier, version and language where supported. For CI, use only an identified real repository/workflow badge; do not fabricate a URL or replace unknown status with a static green “passing” image. A workflow file proves configuration, not successful execution. Omit the build badge if its target is unknown. A TODO is text, never a success badge.
- **Contributing:** reuse the project's supplied policy or link to its actual contributing guide. Do not assert that contributions are welcome, promise review/support, or invent a fork/PR procedure.
- **Licence:** describe the available evidence and link to the existing licence file. Do not pick a licence, change rights, or infer a licence from dependencies. Flag conflicts between manifest and licence text without resolving them on the owner's behalf.

In the handoff, identify the source files used and which commands were documented but not executed. Avoid implying that a generated README is a successful installation or test report.

## Node / TypeScript

Inspect `package.json`, relevant workspaces, lockfiles, `packageManager`, project setup notes and actual scripts. Use the established manager and workspace context. Conflicting managers are an uncertainty, not a reason to silently choose npm.

An existing `start` or `dev` script can justify documenting its invocation, but not claiming it ran successfully. A `bin` declaration identifies a CLI entry point, not necessarily its subcommands or options. Derive usage from code/docs without executing it by default. Do not invent a `start` script, a global package name, an installable registry package or a server port.

## Python

Inspect `pyproject.toml`, requirements files, package metadata and documented environment workflow as text. Do not execute `setup.py` or import the package to discover information.

Use the project's declared manager, interpreter and console-script entry points. Document `pip install -r requirements.txt` only if that file and workflow actually apply. A Python manifest does not establish `main.py`, an application, or a requirement to create a new virtual environment. If suggesting platform-specific activation, label its OS/shell and do not imply execution was verified.

## Go

Inspect `go.mod`, project setup and actual `package main` entry points. Choose the evidenced application path rather than assuming the repository root is runnable. A library-only module should not receive a generic `go run .` instruction.

Document build/test/module commands with their purpose and execution status. Dependency download or mutation is not required merely to generate documentation. Do not infer service prerequisites or runtime environment variables from module names alone.

## Rust

Inspect `Cargo.toml`, workspace members, `src/main.rs`, `src/lib.rs` and declared binary targets. A library-only crate should not receive a generic `cargo run` instruction. For multiple targets, identify the actual binary/package or leave the choice explicit.

Examples of public API use need documented types/functions and relevant features. Do not invent APIs from crate or file names. Document intended commands without claiming a build/test was performed.

## Java / Maven / Gradle

Inspect the actual Maven plugins/goals, Gradle plugins/tasks, configured application class, modules and available wrappers. A `pom.xml` alone does not establish `mvn exec:java`; a Gradle build file alone does not establish a `run` task.

Use wrapper commands only when the wrapper exists. Match shell/platform when offering `./gradlew`, `gradlew.bat`, `./mvnw` or `mvnw.cmd`; do not execute wrappers as a documentation default. Distinguish an application from a library. If a start command is not established, state the gap instead of inventing one.

## API documentation

Use JSDoc, Python docstrings, Go comments, Rust documentation comments and JavaDoc with corresponding source definitions to describe actual interfaces. Source signatures can also establish names and parameters; do not turn missing comments into a claim that no API exists. Label inferred behavior as uncertain and avoid inventing return semantics, guarantees or compatibility.

If evidence is insufficient for a useful API section, omit it or add a precise documentation gap. Do not include every optional section merely to make the README longer.
