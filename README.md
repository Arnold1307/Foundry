# Foundry – Build, CI und Artefakte

> **Status: Entwurf.** Die Specs warten auf Freigabe; dieses Repository enthält noch keinen Code. Foundry ist Phase 5 der SDLC-Kette.

> **Lokale Testkonten:** Nicht anwendbar, da es noch keine ausfuehrbare Anwendung
> gibt. Es gibt keine Login-Seite und daher keinen authentifizierten UI-Screenshot;
> Artefakt- und Build-Testdaten entstehen erst mit der geplanten Implementierung.
> [Lokaler Testdaten- und Funktionsumfang](docs/local-demo.md).

Foundry soll aus einem Commit ein unveränderliches Artefakt mit Digest, SBOM und Herkunftsnachweis bauen. Eine gemeinsame Pipeline soll lokal und in CI laufen; Crucible verantwortet Tests, Aegis die Sicherheitsbewertung und Slipway den Deploy.

![Geplanter Foundry-Ablauf](docs/overview.svg)

## Geplanter Umfang

- Toolchains und Pipeline-Stufen deklarieren und vorhandene Build-Werkzeuge aufrufen.
- Crucible und Aegis integrieren; Images einmal bauen und anhand ihres Digests weiterreichen.
- CycloneDX-SBOM und CI-Provenance erzeugen sowie `build.completed` melden.

Geplant sind Python 3.12, wiederverwendbare GitHub-Actions-Workflows und GitLab-CI-Vorlagen. `foundry run` ist ein **geplanter**, hier noch nicht verfügbarer Befehl. Die dokumentierte GitHub-Actions-Billing-Sperre blockiert den CI-Teil; die geplante lokale Pipeline M1 ist davon unabhängig. Lokal gebaute Artefakte erhalten keine CI-Provenance.

## Einstieg und Dokumentation

- [Einführung und Onboarding](INTRODUCTION.md)
- [Vision und Abgrenzung](specs/01-vision-und-abgrenzung.md)
- [Anforderungen und Akzeptanzkriterien](specs/02-anforderungen.md)
- [Pipeline-Vertrag und Ereignisse](specs/03-schnittstellen-und-ereignisse.md)
- [Architektur und Umsetzungsplan](specs/04-architektur-und-plan.md)

## Engineering-Leitfaden und Agenten

- [Engineering- und Spezifikationsleitfaden](docs/engineering-guide.md)
- [Agent-Anweisungen](AGENTS.md)
- [Skills](.agents/skills/) und [Agents](.agents/agents/)
