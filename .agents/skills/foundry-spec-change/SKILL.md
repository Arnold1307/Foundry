---
name: foundry-spec-change
description: Use when editing Foundry's build, CI, artifact, integration, or architecture specifications.
---

# Foundry spec change

Start with [the engineering guide](../../../docs/engineering-guide.md) and read each document in [`specs/`](../../../specs/).

## Checklist

1. Confirm the change belongs to build, CI, or artifact responsibilities.
2. Preserve requirement identifiers and trace each behavior across requirements, interfaces/events, and architecture.
3. State artifact identity, provenance, lifecycle, and failure semantics when the changed requirement depends on them.
4. Distinguish planned design from implemented automation; record unresolved decisions rather than making assumptions.
5. Check local Markdown links and run `git diff --check`. This repository currently has no executable build service or application test suite.

