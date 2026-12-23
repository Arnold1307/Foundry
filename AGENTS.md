# Agent instructions

Read [the engineering guide](docs/engineering-guide.md) and all four specifications before changing Foundry.

- Code lives in `src/foundry/`, tests in `tests/`. The specs describe a wider target; the README section "Grenzen" lists what is missing. Keep it truthful.
- Preserve traceability across requirements, interfaces/events, and architecture.
- Make artifact provenance, lifecycle, and failure behavior explicit where in scope; mark unknowns as open decisions.
- Do not invent pipelines, runners, registries, release outcomes, or test accounts.
- Run `pytest`, `python demo/run_demo.py` and `git diff --check`; validate Markdown links.

Use the [Foundry spec-change skill](.agents/skills/foundry-spec-change/SKILL.md) and [read-only reviewer](.agents/agents/foundry-spec-reviewer.md).
