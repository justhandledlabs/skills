# Audit Checklist - Robots Sitemap Validator

## Claimed Capability Coverage

- Root Disallow rule requiring user-agent/Allow review: RSV001. Not proof of whole-site blocking for every crawler.
- Malformed or unknown robots directive: backed by rule RSV002.
- Missing Sitemap directive: backed by rule RSV003.
- Sitemap directive points to absent sibling file: backed by rule RSV004.
- Sitemap XML parse failure: backed by rule RSV005.
- loc URL missing scheme or absolute URL: backed by rule RSV006.
- Sitemap count or size guidance issue: backed by rule RSV007.
- Mixed http and https locs: backed by rule RSV008.
- Unsupported XML root: RSV009.
- Missing, empty, duplicate or non-text direct loc entry: RSV010.
- Missing or unsupported sitemap namespace: RSV011.
- Referenced local sibling sitemap not examined in the current scan: RSV012; also listed in unexamined_sitemaps and causes incomplete-coverage exit 2. This does not imply a hosted URL failure.

This is heuristic local evidence, not full schema conformance, effective crawler access or indexing verification. Core loc entries are selected by namespace and direct parent relationship; extension loc values are not audited. Missing, unreadable or skipped explicit inputs and empty scans require follow-up; exit code 2 marks incomplete input coverage.

Format reference checked 2026-11-18: https://www.sitemaps.org/protocol.html. The documented uncompressed size threshold is 52,428,800 bytes; entry threshold is 50,000. Optional fields, extension schemas, host consistency and full URL conformance are not comprehensively validated.

## Manual Review Checklist

- Confirm the local files match the production domain.
- Confirm intentional private-area disallow rules.
- Confirm referenced sitemap files exist in the deploy output.
