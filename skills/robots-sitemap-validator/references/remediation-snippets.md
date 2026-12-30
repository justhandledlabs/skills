# Remediation Snippets - Robots Sitemap Validator

## Robots Block

Review the rule's user-agent group, applicable Allow exceptions and the owner's intended crawler policy before proposing a change. Do not remove intentional training-bot or private-area restrictions merely because a root Disallow rule was flagged. This scanner does not compute effective access or edit the file.

## Missing Sitemap

Consider a Sitemap directive pointing to the canonical sitemap URL. A missing directive is a review flag, not proof the site cannot be discovered. Confirm a hosted sitemap separately before treating a missing local sibling as an outage.

## Bad Sitemap loc

Use absolute URLs with http or https schemes.

This is manual remediation guidance, not a claim that the helper enforces an HTTP(S)-only rule. Its basic URL check accepts other schemes with a host. Review protocol suitability separately.
