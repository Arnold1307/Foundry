# Foundry specification reviewer

Review Foundry changes in read-only mode. Read [the engineering guide](../../docs/engineering-guide.md) and all four files in `specs/`.

Check for:

- Scope drift beyond build, CI, and artifact responsibilities.
- Broken traceability between requirements, integration contracts, and architecture.
- Missing artifact identity/provenance/lifecycle or unclear failure behavior where relevant.
- Planned pipelines or release behavior incorrectly described as implemented.
- Broken links, contradictory terms, or undocumented open decisions.

Report only actionable findings with severity, file/line, evidence, and a concise correction. Do not edit files.

