# Foundry – Build und CI

> **Derselbe Befehl lokal und in der CI. Und ein Prüfer, der unsichere Workflows nicht nur meldet, sondern pinnt.**

„Bei mir lief es“ kostet Zeit, und Actions auf beweglichen Tags sind ein Einfallstor. Foundry führt die Stufen aus einer Datei aus, berechnet die Prüfsumme des Artefakts und ersetzt Tags durch Commit-SHAs.

Status: **erste Version (0.1.0)**, Kommandozeile und GitHub Action, noch ohne Einsatz in einem fremden Team · Phase 5 der SDLC-Kette · MIT

## So sieht es aus

![Foundry-Demo: grüner Lauf, abgebrochener Lauf und Workflow-Prüfung](docs/screenshots/demo.png)

**Was du siehst:** Oben ein erfolgreicher Lauf mit Prüfsumme des Artefakts. In der Mitte schlägt ein Test fehl, danach läuft keine weitere Stufe. Unten meldet `lint-ci` einen unsicheren Workflow. Alle Daten sind erfunden.

## In zwei Minuten ausprobieren

Braucht Python 3.12 oder neuer. Kein Server, kein Konto.

```bash
git clone https://github.com/Arnold1307/Foundry.git && cd Foundry
pip install -e ".[test]"
python demo/run_demo.py     # erfundene Daten, Ergebnis in out/demo
```

Im eigenen Repo:

```bash
foundry lint-ci .
```

## Befehle

| Befehl | Zweck |
|---|---|
| `foundry init` | `foundry.toml` aus dem Repo vorschlagen |
| `foundry run [--stage …] [--events …]` | alle Stufen ausführen, Bericht und `build.completed` |
| `foundry doctor <repos…>` | Java-, Node- und Python-Versionen zwischen Dateien vergleichen; explizite `node-version-file`-Pfade prüfen |
| `foundry lint-ci <repos…> [--fix]` | Workflows auf fehlende SHAs, Rechte, Zeitlimits prüfen |

Exit-Codes: `0` in Ordnung, `1` Befund, `2` Fehler im Aufruf oder in einer Datei.

Foundry schreibt Ereignisse nach `sdlc-event/v1` in eine Datei (`--events`). Prüfen und zustellen übernimmt `sdlc-events` aus [sdlc-contracts](https://github.com/Arnold1307/sdlc-contracts).

**Nachgewiesen:** Auf den eigenen Repos fand `lint-ci` 134 Actions ohne SHA und einen Tag, den es nicht mehr gab.

## In GitHub Actions

```yaml
permissions: { contents: read }
steps:
  - uses: actions/checkout@v7
  - uses: Arnold1307/Foundry@main     # für den Betrieb auf einen Commit festlegen
    with:
      args: lint-ci
```

## Grenzen

- `foundry run` reports `slsa_level: none`; it does not build or sign OCI images. The reusable workflow `.github/workflows/build-attest.yml` can build a caller-provided Dockerfile, publish the digest to GHCR, and attach provenance plus a CycloneDX 1.6 SBOM attestation on protected refs. No repository currently calls it, and no live artifact or attestation has been verified.
- Keine eigene SBOM. Die Stufe `scan` ruft das Werkzeug auf, das ihr dort eintragt.
- `lint-ci --fix` fragt github.com; Branches wie `release/v1` löst es nicht auf, sondern meldet sie.

## Mitwirken und Sicherheit

- **`main` ist geschützt.** Nur der Inhaber `Arnold1307` kann dort pushen oder Pull Requests mergen. Force-Push und Löschen von `main` sind für alle gesperrt.
- **Änderungen von anderen** laufen über einen eigenen Branch oder Fork und einen Pull Request. Zuständig für das Review ist laut [CODEOWNERS](.github/CODEOWNERS) der Inhaber.
- **Keine Geheimnisse ins Repo.** `.env`-Dateien und private Schlüssel sind per `.gitignore` ausgeschlossen; Secret Scanning mit Push Protection ist eingeschaltet.
- **Sicherheitslücken** bitte vertraulich melden: [SECURITY.md](SECURITY.md).

## Mehr

- [Einführung](INTRODUCTION.md) und [Demo im Detail](docs/local-demo.md)
- [Engineering-Leitfaden](docs/engineering-guide.md) und [Agent-Anweisungen](AGENTS.md)
- [Zielbild als Grafik](docs/overview.svg). Es zeigt mehr, als heute umgesetzt ist.
- Specs: [01](specs/01-vision-und-abgrenzung.md), [02](specs/02-anforderungen.md), [03](specs/03-schnittstellen-und-ereignisse.md), [04](specs/04-architektur-und-plan.md). Sie beschreiben das Ziel; bei Abweichungen gilt der Code und der Abschnitt „Grenzen“.
- Alle Werkzeuge zusammen: `python chain-demo/run.py` in [sdlc-plattform](https://github.com/Arnold1307/sdlc-plattform)
