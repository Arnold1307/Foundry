# Foundry 03: Pipeline-Vertrag, Workflows und Ereignisse

> Umsetzungsstand 22.12.2026: Diese Spec beschreibt das Zielbild. Version 0.1.0 setzt einen Teil davon als Kommandozeile um, siehe [README](../README.md#grenzen).

Status: Entwurf · 12.12.2026

## `foundry.toml` (Beispiel SpecLab)

```toml
[repo]
name = "speclab"
registry = "ghcr.io/arnold1307"

[[component]]
name = "backend"
lang = "java"
path = "backend"
build = "mvn -B -q -DskipTests package"
artifact = "image"
dockerfile = "backend/Dockerfile"
paths = ["backend/**", "pom.xml"]

[[component]]
name = "frontend"
lang = "node"
path = "frontend"
build = "npm ci && npm run build"
artifact = "static"
paths = ["frontend/**"]

[tests]               # an Crucible übergeben
unit = true
service = true
contract = true
e2e = "main-only"
```

## Wiederverwendbare Workflows

| Datei | Aufruf | Inhalt |
|---|---|---|
| `.github/workflows/pipeline.yml` | `uses: <owner>/Foundry/.github/workflows/pipeline.yml@<sha>` | Checkout, `foundry run`, Artefakte hochladen; ruft `build-attest.yml` |
| `.github/workflows/build-attest.yml` | `workflow_call` aus einem geschützten Nicht-PR-Ref | `image`, `context`, `dockerfile`; baut und pusht nach GHCR, attests Provenance und CycloneDX-1.6-SBOM, gibt Digest und Attestierungs-URLs aus |
| `.github/workflows/release.yml` | auf Tag `v*` | Changelog prüfen, Release-Notiz, Tag-Digest-Zuordnung |
| `templates/gitlab/pipeline.gitlab-ci.yml` | `include:` | gleiche Stufen für GitLab (Prüfstand nutzt GitLab) |

`pipeline.yml` soll künftig nur `foundry.toml` entgegennehmen; dieser Orchestrator ist noch nicht implementiert. Der aktuelle `build-attest.yml`-Baustein nimmt `image`, `context` und `dockerfile` entgegen. Geheimnisse: keine für den Bau (schlüssellose Signatur über OIDC); `COMPANY_MCP_*` für Ereignisse über Portcullis (CI-Föderation statt statischer Token, sobald Portcullis M2 steht).

Der wiederverwendbare Image-Workflow ist ein Baustein, nicht die Foundry-Orchestrierung: `foundry run` ruft ihn noch nicht auf, kein Repo ist dafür migriert, und `build.completed` wird dadurch noch nicht zugestellt.

## Schnittstelle zu Crucible und Aegis

| Aufruf | Vertrag |
|---|---|
| `crucible run --stage <s> --results out/test-results/<s>/` | Exit-Code 0/1; JUnit-XML und `summary.json` im Ordner; Foundry meldet nichts selbst, Crucible sendet `test.completed` |
| `aegis scan --sbom out/sbom/<komp>.cdx.json --image <digest>` | Exit-Code 0/1; SARIF in `out/security/`; Aegis sendet `security.gate_evaluated` |

Foundry kennt die Inhalte nicht. Fehlen die CLIs, bricht die jeweilige Stufe mit „Crucible/Aegis nicht installiert“ ab (nie stilles Überspringen).

## Ereignisse

| Typ | Richtung | Payload (Entwurf) |
|---|---|---|
| `build.completed` | produziert | `artifact_digest`, `image`, `repo`, `component`, `commit`, `version`, `sbom_uri`, `provenance_uri`, `slsa_level` (`L3`/`L2`/`none`), `stages {name: status}`, `duration_s`, optional `task_ref` |
| `merge.approved` | konsumiert (nur Anzeige im Bericht) | – |

`spec_ref` im Umschlag, wenn der Merge-Commit einen Trailer `Spec-Ref:` trägt (ACTOR setzt ihn beim Merge, Änderung in ACTOR).

## Ausgabe-Ordner (lokal und CI gleich)

```
out/
  build/<komp>/            Bau-Ausgaben
  test-results/<stufe>/    von Crucible
  security/                von Aegis (SARIF)
  sbom/<komp>.cdx.json
  provenance/<komp>.intoto.jsonl   (nur CI)
  report.json              Stufenstatus, Digests, Dauer
```

## Änderungen bei Nachbarn

- sdlc-plattform: `deploy.yml` baut nicht mehr selbst (geht an Slipway, nimmt Digest). Golden Path liest Digests aus `report.json`.
- ACTOR: Merge-Commit mit Trailern `Spec-Ref:` und `Task-Ref:`.
- Alle Repos: `foundry.toml`, Toolchain-Dateien, CI-Hülle statt eigener Workflows (Migration je Repo, M2).
