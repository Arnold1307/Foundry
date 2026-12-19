# Agent instructions

Read [the engineering guide](docs/engineering-guide.md) and all four specifications before changing Foundry.

- Treat the repository as a design specification, not an implemented build or CI product.
- Preserve traceability across requirements, interfaces/events, and architecture.
- Make artifact provenance, lifecycle, and failure behavior explicit where in scope; mark unknowns as open decisions.
- Do not invent pipelines, runners, registries, release outcomes, or test accounts.
- Check Markdown links and run `git diff --check`; do not report runtime tests.

Use the [Foundry spec-change skill](.agents/skills/foundry-spec-change/SKILL.md) and [read-only reviewer](.agents/agents/foundry-spec-reviewer.md).

