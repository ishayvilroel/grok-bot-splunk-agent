# grok-bot-splunk-agent

**Sagi is a Splunk expert agent for Grok Bot.**

[![CI](https://github.com/ishayvilroel/grok-bot-splunk-agent/actions/workflows/ci.yml/badge.svg)](https://github.com/ishayvilroel/grok-bot-splunk-agent/actions/workflows/ci.yml)

## What the bot does

- Writes, explains, reviews and optimizes SPL searches, with performance best practices.
- Builds and fixes dashboards in Simple XML and Dashboard Studio.
- Designs schedules, trigger conditions, throttling and actions for alerts and saved searches.
- Advises on architecture, sizing, clustering, SmartStore and Splunk Cloud vs Enterprise.
- Helps with administration and maintenance, including conf file precedence, inputs, parsing, licensing and upgrades.
- Troubleshoots ingestion, indexing and search problems using read-only diagnostics first.
- Explains Enterprise Security, correlation searches, Risk-Based Alerting, SOAR and ITSI.

## Phase-1 scope

- Knowledge and advice only, with no live Splunk connection. Live access stays disabled until the owner explicitly enables it.
- The bot never installs Splunk on the computer.
- The bot never signs up for a Splunk Cloud trial or any other service without the owner's explicit approval.
- Submit credentials only through the secure in-chat form.
- The bot sanitizes examples from your environment by replacing IP addresses, hostnames and usernames with placeholders such as `10.0.0.x`, `host01` and `user01`.

## Repository layout

```text
grok-bot-splunk-agent/
├── .github/workflows/ci.yml        # Repository checks
├── README.md
├── LICENSE                         # MIT License
├── THIRD_PARTY_NOTICES.md
├── bot/
│   ├── description.md              # Bot instructions
│   ├── profile.json                # Name, title and instructions
│   └── profile.md                  # Readable profile and instructions
├── evals/
│   ├── README.md
│   └── evals.json                  # Skill evaluation prompts
├── scripts/validate.py             # Local repository validator
└── skill/
    └── splunk-expert/
        ├── SKILL.md                # Workflow, routing table and safety rules
        ├── ATTRIBUTION.md          # Credit to the source skill
        ├── LICENSE                 # Upstream MIT license
        └── references/
            ├── architecture.md
            ├── spl-guide.md
            ├── development.md
            ├── administration.md
            ├── security-es.md
            └── splunk-quick-reference.md
```

## How to set it up on Grok Bot

1. Create a bot named **Sagi** with the title **Splunk Bot**.
2. Paste the contents of [bot/description.md](bot/description.md) as its instructions. The `description` field in [bot/profile.json](bot/profile.json) contains the same text.
3. Add the [skill/splunk-expert/](skill/splunk-expert/) folder, including `SKILL.md` and `references/`, as a skill named `splunk-expert`.
4. Make sure the bot loads the `splunk-expert` skill before answering Splunk questions.

## Bot template

<!-- BOT_TEMPLATE_LINK -->
Template link coming soon.

## Evals

After setup, submit each `prompt` from [evals/evals.json](evals/evals.json) to the bot and compare the response with its `expected_output`. Use the expected output to check that the response covers the requested behavior. See [evals/README.md](evals/README.md) for provenance.

## Credit and license

The `splunk-expert` skill, references and evals are derived from the MIT-licensed [ishayvilroel/superman-splunk](https://github.com/ishayvilroel/superman-splunk) repository. See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) for the upstream license and [skill/splunk-expert/ATTRIBUTION.md](skill/splunk-expert/ATTRIBUTION.md) for the list of changes.

MIT License. See [LICENSE](LICENSE).

Splunk is a trademark of Splunk LLC. This project has no affiliation with or endorsement from Splunk LLC.
