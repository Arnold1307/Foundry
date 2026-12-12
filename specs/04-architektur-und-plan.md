# Werkbank 04: Architektur und Umsetzungsplan

Status: Entwurf · 12.12.2026

## Bauen oder einbinden

| Baustein | Optionen | Entscheidung |
|---|---|---|
| Pipeline-Logik | Dagger, Earthly, Make/just, eigene CLI | **Eigene Python-CLI** `werkbank`: gleiche Sprache wie Prüfstand und Testfeld, keine zusätzliche Engine. Dagger als spätere Option dokumentiert. |
| Image-Bau | Dockerfile + Buildx, Jib, Buildpacks | Buildx als Standard; Jib erlaubt für Java ohne Docker-Daemon |
| SBOM | Syft, CycloneDX-Plugins je Ökosystem | Plugins je Ökosystem (genauer), Syft für Images |
| Signatur/Provenance | cosign mit Schlüssel, Sigstore schlüssellos, GitHub Attestations | GitHub Attestations (Sigstore) in CI; cosign-Schlüssel entfällt |
| Registry | GHCR, Harbor | GHCR (vorhanden); Harbor bei On-Prem-Bedarf |
| Changelog/Release | release-please, semantic-release, eigene Prüfung | eigene schlanke Prüfung (Changelogs werden bereits von Hand gepflegt) |

## Aufbau

```
werkbank/
  src/werkbank/
    cli.py                 # run | doctor | lint-ci | release | init
    config.py              # werkbank.toml lesen und prüfen
    stages/                # prepare, build, package, attest, publish, report
    adapters/              # java.py, node.py, python.py, image.py
    hooks/                 # Aufruf testfeld/schild
    events.py              # build.completed (sdlc-event/v1)
    ci/                    # lint-ci Regeln
  .github/workflows/       # pipeline.yml, build-attest.yml, release.yml
  templates/gitlab/
  docs/runner-selbstgehostet.md
  tests/
```

## Migration der Repos (M2)

Reihenfolge nach Risiko: sdlc-contracts (klein, Java+Python) → Pipeline/Prüfstand (Python) → SpecLab (Java+Node, größte Suite) → ACTOR (Electron) → company-brain → company-mcp → ai-learning → neue Phasenprojekte (starten direkt mit Werkbank). Je Repo: `werkbank.toml`, Toolchain-Dateien, alte Workflows durch Hülle ersetzen, ein lokaler Lauf mit Testzahlen-Vergleich als Nachweis.

## Meilensteine

| M | Inhalt | Fertig, wenn |
|---|---|---|
| M0 | Specs frei, Repo, `werkbank init` | Vorlage erzeugt `werkbank.toml` für ein Test-Repo |
| M1 | `run` lokal für Java/Node/Python inkl. `package` und SBOM, `doctor`, `report.json` | AK-1, AK-3, AK-6 grün für sdlc-contracts und SpecLab |
| M2 | CI-Hülle, `build-attest.yml` (SLSA L3), `build.completed`, `lint-ci`; Migration aller Repos | AK-2, AK-4, AK-5 grün (setzt freigeschaltete Actions oder selbstgehosteten Runner voraus) |
| M3 | GitLab-Vorlage, Kostenbericht, selbstgehosteter Runner, Release-Workflow | Minutenbericht für einen Monat; GitLab-Lauf für Prüfstand |

## Abhängigkeiten

- Testfeld M1 und Schild M1 (CLIs) für die Stufen `test:*` und `scan`; bis dahin bricht die Stufe ab.
- sdlc-contracts: Fixture und Payload-Schema `build.completed`.
- GitHub Billing oder selbstgehosteter Runner für M2.

## Risiken

| Risiko | Gegenmaßnahme |
|---|---|
| Eigene CLI wird zum zweiten Build-System | Werkbank ruft nur vorhandene Werkzeuge (Maven, npm, uv) auf; keine eigene Abhängigkeitsauflösung |
| Lokal ≠ CI trotz gleichem Befehl | Bau in Container-Image `werkbank-runner` mit gepinnten Toolchains (Option `--container`) |
| Billing-Sperre bleibt | M1 vollständig lokal nutzbar; A-12 als Ausweg, Provenance-Stufe ehrlich ausgewiesen |
| Migrationsaufwand über acht Repos | Je Repo ein PR, alte Workflows bleiben bis zum ersten grünen Werkbank-Lauf |
