# Foundry 01: Vision und Abgrenzung

> Umsetzungsstand 22.12.2026: Diese Spec beschreibt das Zielbild. Version 0.1.0 setzt einen Teil davon als Kommandozeile um, siehe [README](../README.md#grenzen).

Status: Entwurf · 12.12.2026 · Übernimmt aus WS-12: A-4, A-8, A-9 (Bau-Teil); aus WS-21: A-4

## Problem

1. **Kein CI-Lauf belegt.** Seit dem 25.11.2026 bricht jeder GitHub-Actions-Lauf vor dem ersten Job ab (Billing-Sperre). Alle Merges seitdem sind ungeprüft. Die Pipeline-Logik steckt in YAML und ist ohne GitHub nicht ausführbar.
2. **Jedes Repo baut anders.** Neun Repos, drei Sprachen, eigene Workflows. JDK 21 und 25 nebeneinander; die Toolchain ist nicht überall an einer Stelle deklariert (WS-21 A-4).
3. **Build ≠ Deploy-Artefakt.** `deploy.yml` baut das Image selbst. Damit ist nicht belegt, dass das deployte Artefakt das getestete ist.
4. **Keine Herkunft.** SBOM entsteht nur im Security-Workflow, Provenance gar nicht. Der Nachweis kann nicht zeigen, aus welchem Commit und mit welchem Workflow ein Image gebaut wurde.
5. **CI-Hygiene ungeprüft.** Action-Versionen sind Tags statt SHAs; Dependabot-Major-Sprünge der Actions wurden ohne CI gemergt.

## Ziel

Jedes Repo baut mit einem gemeinsamen, lokal ausführbaren Pipeline-Gerüst genau ein unveränderliches Artefakt je Commit, mit SBOM und Provenance auf SLSA Build Level 3, und meldet es als `build.completed`. Die CI-Datei ist nur eine Hülle um `foundry run`.

## Nutzer

| Nutzer | Nutzen |
|---|---|
| Entwicklung | `foundry run` lokal = CI; schnelle Rückmeldung ohne Push |
| Plattform | ein Ort für Toolchains, Caching, Pinning, Kosten |
| Slipway, Aegis | eindeutiger Digest mit SBOM und verifizierbarer Herkunft |
| Auditor | Provenance je Release im Nachweis |

## Abgrenzung

| Nachbar | Grenze |
|---|---|
| Crucible | Foundry ruft die Stufen `unit`, `service`, `contract`, `e2e` auf und reicht Ergebnisse weiter. Was eine Stufe testet, wie Ergebnisse ausgewertet und gemeldet werden, gehört Crucible. |
| Aegis | Foundry erzeugt die SBOM (beim Bau ist sie am genauesten) und ruft Aegis-Scans auf. Bewerten, Blockieren und Ausnahmen gehören Aegis. |
| Slipway | Foundry endet mit Artefakt in der Registry und `build.completed`. Slipway baut nie selbst (Build once, deploy many). |
| Prüfstand | Prüfstand bleibt read-only Review und kann in der Pipeline als Schritt laufen; sein Ergebnis ist kein Build-Gate. |
| sdlc-plattform | Golden Path nutzt Foundry-Artefakte statt eigener Image-Builds (`GOLDEN_PATH_IMAGE_DIGEST`). |

## Recherche: Stand der Praxis

| Praxis / Werkzeug | Erkenntnis | Übernahme |
|---|---|---|
| SLSA v1.0, GitHub Artifact Attestations | Attestations allein = Build L2; Build im **wiederverwendbaren Workflow** isoliert vom Aufrufer = Build L3; Prüfung mit `gh attestation verify --signer-workflow` | Ja: Bau-Workflow in Foundry, Aufruf per `workflow_call` |
| Sigstore / cosign | schlüssellos über OIDC, Transparenzlog | Ja, schlüssellos statt `COSIGN_PRIVATE_KEY` (heute in `deploy.yml`) |
| „Pipeline as code, YAML dünn“ (Dagger, Earthly, Make/just) | Logik portabel und lokal ausführbar; CI-Anbieter austauschbar | Ja, eigene CLI `foundry` (Python, wie Prüfstand); Dagger bewertet, aber zusätzliche Laufzeit (Engine-Container) |
| Reproducible Builds | Bit-identisch ist bei Java/npm aufwendig | Ziel nur „deterministisch genug“: gepinnte Toolchains, Lockfiles, `SOURCE_DATE_EPOCH`; kein Bit-Vergleich in M1 |
| OpenSSF Scorecard | prüft u. a. Pinned-Dependencies, Token-Permissions, Branch-Protection | Als Hygiene-Prüfung (Ausführung in Aegis, Regeln hier umgesetzt) |
| GitHub-Actions-Kosten | Minutenbudget, Caching, Concurrency-Abbruch, Pfadfilter | Ja, A-11 |

Quellen: [GitHub Docs – Artifact attestations](https://docs.github.com/en/actions/concepts/security/artifact-attestations), [SLSA L3 mit wiederverwendbaren Workflows](https://docs.github.com/ru/actions/how-tos/security-for-github-actions/using-artifact-attestations/using-artifact-attestations-and-reusable-workflows-to-achieve-slsa-v1-build-level-3), [GitHub Blog](https://github.blog/enterprise-software/devsecops/enhance-build-security-and-reach-slsa-level-3-with-github-artifact-attestations/), [OpenSSF Scorecard](https://github.com/ossf/scorecard).

## Nicht-Ziele

- Kein eigener CI-Server, kein eigener Runner-Pool in M1 (selbstgehosteter Runner ist Option in M3).
- Keine Monorepo-Umstellung.
- Keine Bit-Reproduzierbarkeit als Pflicht.
