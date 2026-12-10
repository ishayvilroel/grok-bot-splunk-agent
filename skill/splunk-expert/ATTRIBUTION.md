# Attribution

The `splunk-expert` skill in this folder is adapted from the public repository
**superman-splunk** by ishayvilroel: https://github.com/ishayvilroel/superman-splunk
(commit c61d9a247f3e, 2026-05-06), released under the MIT License.

Changes made for this adaptation:

- Renamed the skill from `superman-splunk` to `splunk-expert` and rewrote the description in the "Use when..." trigger style.
- Replaced the persona-style introduction with a step-by-step agent workflow (clarify environment, pick reference, write complete output, check, flag uncertainty).
- Added explicit coverage of dashboards, alerts and saved searches, and troubleshooting in the description and routing table.
- Added safety rules: no credentials in chat, sanitization of IP addresses, hostnames and usernames, read-only verification first, and flagging destructive admin actions.
- Moved `docs/splunk-quick-reference.md` into `references/`.
- Moved SQL-style `--` comment lines out of SPL code blocks in `references/security-es.md` (SPL comments use triple backticks, and `--` would be parsed as search terms).

The reference content itself is otherwise unchanged, except for the corrections listed below. The original MIT copyright notice is kept in `LICENSE`.

## Changes from the original

Corrections made after checking the official Splunk documentation (2026-12-10):

1. **`references/administration.md`, "Data Masking (PII Redaction)"**
   - Original: `REGEX = \d{3}-\d{2}-(?P<last4>\d{4})` with `FORMAT = SSN-REDACTED-$1` and `DEST_KEY = _raw`. Because `DEST_KEY = _raw` replaces the whole raw event with the expanded `FORMAT`, the event would be reduced to `SSN-REDACTED-<last4>`, losing the rest of the event. The props.conf `SEDCMD` line also replaced the whole SSN instead of keeping the last 4 digits.
   - Fixed: `REGEX = ^(.*?)(?<!\d)\d{3}-\d{2}-(\d{4})(?!\d)(.*)$` with `FORMAT = $1XXX-XX-$2$3`, which keeps the text before and after the SSN and its last 4 digits. Added the matching `TRANSFORMS-mask_ssn` line for props.conf, a `SEDCMD` alternative with the `g` flag, and notes on multiple matches per event and `LOOKAHEAD`. The regex was tested locally with Python `re` on sample events.
   - Sources: https://docs.splunk.com/Documentation/Splunk/latest/Admin/Transformsconf (FORMAT uses `$n` for numbered capturing groups; if REGEX does not have n groups, the matching fails; DEST_KEY stores the expanded FORMAT), https://docs.splunk.com/Documentation/Splunk/latest/Data/Anonymizedata (anonymizing with a transforms.conf regex transform: `$1` = text before, `$2` = text after; SEDCMD alternative; LOOKAHEAD).

2. **`references/administration.md`, "License Management"**
   - Original: "Violations: 5 within 30 days triggers a warning stack that disables search."
   - Fixed: distinguishes a license warning from a license violation and lists current thresholds by license type: Enterprise stack under 100 GB/day (8.1.0 and later) violates after 45 warnings in a rolling 60-day window and search is blocked; Enterprise stack of 100 GB/day or more gets warnings but search is not disabled; Trial, Dev/Test and Developer licenses violate after 5 or more warnings in a rolling 30-day period; Free license after 3 or more. Notes the older behavior (5 warnings in 30 days for Enterprise licenses in general, for example in the 8.2 docs).
   - Sources: https://docs.splunk.com/Documentation/Splunk/latest/Admin/Aboutlicenseviolations (current table by license type), https://www.splunk.com/en_us/resources/splunk-enterprise-license-enforcement-faq.html (8.1.0 and the 100 GB threshold), https://docs.splunk.com/Documentation/Splunk/8.2.12/InheritedDeployment/Licensing (older wording).

3. **`references/spl-guide.md`, "Dashboard Studio"**
   - Original: "Stored as JSON in `data/ui/views/` with `version="1.1"` attribute."
   - Fixed: "Stored in the app's `data/ui/views/` directory as an XML view whose root is `<dashboard version="2">`; the JSON dashboard definition sits inside a `<definition><![CDATA[ ... ]]></definition>` element."
   - Source: https://docs.splunk.com/Documentation/Splunk/latest/DashStudio/RESTusage (root node `<dashboard version="2">`, JSON definition wrapped in `<definition>`, `data/ui/views` endpoint).

Splunk, Splunk Enterprise, Splunk Cloud Platform, Splunk Enterprise Security and Splunk SOAR are trademarks of Splunk LLC. This project is not affiliated with or endorsed by Splunk.
