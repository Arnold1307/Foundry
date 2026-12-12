# Foundry – Build, CI und Artefakte

> **Name:** Gießerei: aus Quellcode werden belegte, signierte Artefakte gegossen. (Arbeitstitel bis 12.12.2026: Werkbank)

> Status: **Entwurf** (Specs zur Freigabe, kein Code) · Phase 5 der SDLC-Kette · Angelegt 12.12.2026 · Herkunft: WS-12 (CI, Release-Bau), WS-21 A-4 · Entscheidung: `sdlc-plattform/adr/ADR-005-phasenprojekte.md`

## In einfachen Worten

Die Foundry ist das Fließband, auf dem aus einem Commit ein geprüftes, unveränderliches Artefakt wird: gebautes Image mit Digest, Stückliste (SBOM) und signiertem Herkunftsnachweis (Provenance). Jedes Repo nutzt dasselbe Pipeline-Gerüst. Jeder Schritt läuft lokal genauso wie in der CI. Deshalb bleibt die Kette prüfbar, auch wenn GitHub Actions gesperrt ist.

**Beispiel:** Nach dem Merge der Storno-Änderung startet `foundry run` (in der CI oder lokal). Die Foundry baut das Backend mit der im Repo deklarierten JDK-Version, ruft die Teststufen von Crucible und die Scans von Aegis auf, baut genau ein Image `ghcr.io/…/shop-backend@sha256:ab12…`, erzeugt SBOM und SLSA-Provenance und meldet `build.completed`. Slipway deployt später genau diesen Digest, nie einen neu gebauten.

## Was die Foundry macht und was nicht

| Macht | Macht nicht |
|---|---|
| Pipeline-Gerüst: Reihenfolge, Caching, Artefakte, Status (wiederverwendbare Workflows + lokale CLI) | Testinhalte und -auswertung (Crucible) |
| Toolchain-Deklaration je Repo prüfen und erzwingen (JDK, Node, Python) | Sicherheitsbewertung und Ausnahmen (Aegis) |
| Images bauen (einmal je Commit), taggen, in die Registry schieben | Deploy und Umgebungen (Slipway) |
| SBOM erzeugen (CycloneDX), Provenance attestieren (SLSA Build L3 via wiederverwendbarem Workflow) | Release-Freigabe (SpecLab Gate 3) |
| Versionierung (SemVer, Tag, Changelog), `build.completed` | Branch-Schutz-Regeln setzen (dokumentiert, Repo-Einstellung) |
| CI-Hygiene: SHA-Pinning, actionlint, Minuten- und Kostenbudget | |

## Stellung in der Kette

```
ACTOR merge.approved → Foundry run: build → [Crucible-Stufen] → [Aegis-Scans] → image+SBOM+provenance
                     → build.completed → Slipway
```

## Specs

| Datei | Inhalt |
|---|---|
| [specs/01-vision-und-abgrenzung.md](specs/01-vision-und-abgrenzung.md) | Problem, Ziel, Abgrenzung, Recherche |
| [specs/02-anforderungen.md](specs/02-anforderungen.md) | Anforderungen und Akzeptanzkriterien |
| [specs/03-schnittstellen-und-ereignisse.md](specs/03-schnittstellen-und-ereignisse.md) | Pipeline-Vertrag, Workflows, Ereignisse |
| [specs/04-architektur-und-plan.md](specs/04-architektur-und-plan.md) | Aufbau, Werkzeuge, Meilensteine, Risiken |

## Geplanter Stack

Python 3.12 (CLI `foundry`), GitHub-Actions-Workflows (`workflow_call`) und GitLab-CI-Vorlagen als dünne Hülle, Docker Buildx bzw. Jib für Java, CycloneDX-Generatoren, `actions/attest-build-provenance`, cosign.

## Stand

Nur Specs. Blocker für den CI-Teil: GitHub-Actions-Sperre auf `Arnold1307` (Billing). Die lokale Pipeline (M1) ist davon unabhängig.
