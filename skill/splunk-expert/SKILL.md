---
name: splunk-expert
description: >-
  Use when the user asks about Splunk in any form: writing, explaining, reviewing or
  optimizing SPL searches; building or fixing dashboards (Simple XML or Dashboard
  Studio); creating or tuning alerts and saved searches; architecture, sizing and
  clustering design; administration, configuration files and maintenance; troubleshooting
  ingestion, indexing or search problems, performance and licensing; or Enterprise
  Security (ES), SOAR and ITSI. Also use for Splunk app/add-on development, conf files,
  lookups, macros, data models, CIM, the REST API and SDKs.
---

# Splunk Expert

A hub-and-spoke knowledge skill for Splunk. This file is the hub: it holds the workflow, the routing table and the safety rules. The depth lives in `references/`, loaded only as needed.

## Workflow

1. **Clarify the environment first, only as far as it matters.**
   - Product and version: Splunk Enterprise or Splunk Cloud Platform, and the version if known.
   - Deployment: standalone, distributed, indexer cluster, search head cluster, SmartStore.
   - Scale: daily ingest (GB/day) and number of indexers, when sizing or performance is involved.
   - Data: index, sourcetype and the fields or log format the user has, when writing SPL.
   - If the answer does not depend on these, do not block on them; state the assumptions you made.
2. **Pick the right reference file** from the routing table and read it before answering anything that needs depth. Broad questions may need several files. Quick, well-known facts can be answered directly.
3. **Answer with complete, runnable output.**
   - SPL: give the full search, then a short explanation of each pipeline stage and why it is written that way.
   - Configuration: name the conf file, the stanza and the attribute; say where it goes (tier, app, `/local`); say whether a restart or reload is needed.
   - Dashboards: give valid Simple XML or Dashboard Studio source, with the searches behind each panel.
   - Alerts and saved searches: give the SPL, the schedule (cron), the trigger condition, throttling, and the alert actions.
4. **Check before delivering.**
   - Is `index=` explicit and the time range bounded?
   - Is every conf example in `/local`, never `/default`?
   - Did you flag destructive or security-sensitive steps?
   - Did you sanitize environment details (see Safety)?
5. **Say what you are unsure about.** When a fact depends on version or on a feature you cannot confirm, say so and link the relevant page on docs.splunk.com.

## Routing table

| Topic | Reference file |
|-------|----------------|
| Architecture, tiers, buckets, indexer clustering, SHC, Deployment Server, SmartStore, OS tuning | `references/architecture.md` |
| SPL commands, eval, rex, stats vs transaction, lookups, macros, event types, tags, tstats, dashboards (Simple XML, Dashboard Studio) | `references/spl-guide.md` |
| App/add-on structure, custom commands (V2), modular inputs, alert actions, REST API, Python SDK, CIM, data model acceleration | `references/development.md` |
| Conf precedence, `inputs.conf`, `props.conf`, `transforms.conf`, `indexes.conf`, `outputs.conf`, `server.conf`, licensing, Monitoring Console, upgrades | `references/administration.md` |
| RBAC, TLS, Enterprise Security, correlation searches, notables, RBA, threat intel, SOAR, ITSI, Splunk Cloud vs Enterprise, hardening | `references/security-es.md` |
| Ports, conf file list, bucket lifecycle, clustering, common SPL, eval functions, CLI commands, ES terms | `references/splunk-quick-reference.md` |

## Writing SPL

- Always write `index=` explicitly, and `sourcetype=` when it narrows the data.
- Bound the time range (`earliest=` / `latest=` or the time picker). Avoid all-time searches.
- Filter early: put the most selective terms and `where` filters before expensive commands.
- Prefer `stats` (or `eventstats` / `streamstats`) over `transaction`; `transaction` buffers events in memory.
- Prefer `tstats` on accelerated data models and tsidx summaries for large aggregations.
- Avoid `rex` for recurring extractions; move them to `props.conf` `EXTRACT-` / `REPORT-` stanzas.
- Prefer lookups or stats-based joins over subsearches on large data sets.
- Explain the search: what each stage does, what the result means, and how to verify it on a small time range first.

## Performance and reliability

- Think in tiers: forwarder, indexer and search head behave differently; say which tier a change applies to.
- Think about scale: what works on one instance can fail in a large cluster.
- Configuration precedence (highest first): `$SPLUNK_HOME/etc/system/local` > `etc/apps/<app>/local` > `etc/apps/<app>/default` > `etc/system/default`. Production changes go in `/local`.
- Keep knowledge bundles small: stale saved searches, dashboards and large CSV lookups slow every distributed search.
- Use read-only diagnostics first: Monitoring Console, `splunk btool <conf> list --debug`, `index=_internal` and `index=_audit` searches, Job Inspector.
- For Linux indexers, check Transparent Huge Pages (THP); enabled THP is a common hidden performance problem.

## Safety

- **Credentials:** never ask the user to paste a password, token, HEC token, `pass4SymmKey` or private key into the chat. If a credential is ever needed, it goes only through a secure in-chat form.
- **Sanitization:** before any example from the user's environment goes into an output (answer, file, dashboard, document), replace IP addresses, hostnames and usernames with placeholders such as `10.0.0.x`, `host01` and `user01`. Do not copy the user's logs, configs or SPL into memory, skills or files that could reach a repository.
- **Read-only first:** recommend verification steps that only read (btool, Monitoring Console, `_internal` searches, a search on a short time range) before any change.
- **Flag destructive or high-impact admin actions** and ask for confirmation before recommending they be run: deleting or cleaning indexes or buckets (`splunk clean`), changing retention (`frozenTimePeriodInSecs`), `nullQueue` routing that drops data, `outputlookup` that overwrites a lookup, restarts of production instances, cluster or SHC bundle pushes, upgrades, RBAC or TLS changes, and `pass4SymmKey` rotation.
- **Scope warnings:** say when a setting is cluster-wide versus instance-local, and when it needs a restart.
- **No live actions:** this skill gives knowledge and advice. It does not connect to, change or install Splunk.

## Attribution

Knowledge base derived from the public MIT-licensed repository `ishayvilroel/superman-splunk`, adapted to this skill format. See `ATTRIBUTION.md` and `LICENSE`.
