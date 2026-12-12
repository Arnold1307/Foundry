# Werkbank 03: Pipeline-Vertrag, Workflows und Ereignisse

Status: Entwurf · 12.12.2026

## `werkbank.toml` (Beispiel SpecLab)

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

[tests]               # an Testfeld übergeben
unit = true
service = true
contract = true
e2e = "main-only"
```

## Wiederverwendbare Workflows

| Datei | Aufruf | Inhalt |
|---|---|---|
| `.github/workflows/pipeline.yml` | `uses: <owner>/Werkbank/.github/workflows/pipeline.yml@<sha>` | Checkout, `werkbank run`, Artefakte hochladen; ruft `build-attest.yml` |
| `.github/workflows/build-attest.yml` | intern (isoliert, SLSA L3) | Image bauen, push, SBOM- und Provenance-Attestation |
| `.github/workflows/release.yml` | auf Tag `v*` | Changelog prüfen, Release-Notiz, Tag-Digest-Zuordnung |
| `templates/gitlab/pipeline.gitlab-ci.yml` | `include:` | gleiche Stufen für GitLab (Prüfstand nutzt GitLab) |

Die Aufrufer übergeben nur `werkbank.toml`. Geheimnisse: keine für den Bau (schlüssellose Signatur über OIDC); `COMPANY_MCP_*` für Ereignisse über Pforte (CI-Föderation statt statischer Token, sobald Pforte M2 steht).

## Schnittstelle zu Testfeld und Schild

| Aufruf | Vertrag |
|---|---|
| `testfeld run --stage <s> --results out/test-results/<s>/` | Exit-Code 0/1; JUnit-XML und `summary.json` im Ordner; Werkbank meldet nichts selbst, Testfeld sendet `test.completed` |
| `schild scan --sbom out/sbom/<komp>.cdx.json --image <digest>` | Exit-Code 0/1; SARIF in `out/security/`; Schild sendet `security.gate_evaluated` |

Werkbank kennt die Inhalte nicht. Fehlen die CLIs, bricht die jeweilige Stufe mit „Testfeld/Schild nicht installiert“ ab (nie stilles Überspringen).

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
  test-results/<stufe>/    von Testfeld
  security/                von Schild (SARIF)
  sbom/<komp>.cdx.json
  provenance/<komp>.intoto.jsonl   (nur CI)
  report.json              Stufenstatus, Digests, Dauer
```

## Änderungen bei Nachbarn

- sdlc-plattform: `deploy.yml` baut nicht mehr selbst (geht an Rampe, nimmt Digest). Golden Path liest Digests aus `report.json`.
- ACTOR: Merge-Commit mit Trailern `Spec-Ref:` und `Task-Ref:`.
- Alle Repos: `werkbank.toml`, Toolchain-Dateien, CI-Hülle statt eigener Workflows (Migration je Repo, M2).
