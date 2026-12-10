# Splunk Expert evals

[`evals.json`](evals.json) contains five prompts and expected outputs for a manual sanity check of the `splunk-expert` skill. Load the skill, submit each `prompt` in a fresh bot conversation, and compare the response with `expected_output`. Check whether it covers the expected points and respects the bot's advice-only scope. The expected outputs describe what to look for, so the wording can vary.

The cases come from the MIT-licensed [superman-splunk](https://github.com/ishayvilroel/superman-splunk) repository at commit `c61d9a247f3e2839519b2d33a7fb1f914ea70f76`. The only change to the JSON is the top-level `skill_name`, renamed from `superman-splunk` to `splunk-expert`. See [Third-party notices](../THIRD_PARTY_NOTICES.md) for the upstream license.
