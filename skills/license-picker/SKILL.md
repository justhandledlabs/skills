---
name: license-picker
description: Fill a user-selected bundled license template with holder and year details. Use when the user wants to prepare license text from a chosen option; does not choose a license or provide legal advice.
license: MIT
metadata:
  author: JustHandled Labs
  version: 1.0.1
  price: $0
  credits: "0"
  triggers: "add a license to my project; create a LICENSE file; which open source license"
---

# License Picker

Fill a bundled template from the user's selected license id, holder name and year. Some bundled options are notices or abbreviated texts, not complete licenses. The GPL-3.0 and MPL-2.0 templates explicitly direct the user to review full terms separately. Review completeness and suitability before using any output. This generator prints to stdout by default and writes LICENSE only with --write.

## Workflow

1. Obtain the user's selected supported license id; do not choose it on their behalf.
2. From the complete package folder, run `python -B scripts/generate_license.py --license <selected-id> --holder <holder-name> --year <year>`, quoting values that contain spaces. Use the installed Python command for the intended environment.
3. Review the generated license text.
4. Write LICENSE only with --write. Existing files require --force.

For example, after the user has selected MIT, `python -B scripts/generate_license.py --license mit --holder 'Example Company' --year 2026` previews text without writing a file. `--write` writes to `LICENSE` in the current working directory; `--output <path>` selects a different destination. Confirm the intended project destination before writing; it need not be the skill package folder. Adding `--output` alone does not enable writing.

## Guardrails

- Do not choose a license for the user as legal advice.
- Do not fetch license text from the network.
- Do not overwrite LICENSE unless --force is present.

## Verification

Run python -B tests/test_license.py from the package folder. The bundled tests check selected template substitution and input rejection without an external fixture. They do not establish legal suitability or completeness.

## Limits

Requires Python 3.10+ and all bundled templates. No network access or third-party runtime dependency. Input JSON must be an object; holder and license are non-empty strings, year a non-empty string or integer. Year text is not validated as a legal copyright date. Explicit CLI values take precedence over JSON, including empty values that are rejected. Unknown IDs fail instead of producing success. Read references/supported-options.md for file-write behavior and limits. This is not legal advice.

## Licence

This package is licensed under the MIT License. See [LICENSE.md](LICENSE.md) for the copyright and permission notice; retain that notice as the licence requires.
