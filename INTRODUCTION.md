# Einführung in Foundry

Foundry soll Build-Abläufe vereinheitlichen und das getestete Artefakt über seinen Digest bis zum Deploy nachvollziehbar machen. Sie ersetzt weder die Testauswertung von Crucible noch die Gates von Aegis.

![Geplanter Foundry-Ablauf](docs/overview.svg)

## Erste Schritte

1. Lies [Vision und Abgrenzung](specs/01-vision-und-abgrenzung.md) und das Prinzip „einmal bauen, mehrfach deployen“.
2. Studiere die [Anforderungen](specs/02-anforderungen.md): Stufenfolge, Toolchains, SBOM und Unterschiede zwischen lokaler und CI-Provenance.
3. Der [Pipeline-Vertrag](specs/03-schnittstellen-und-ereignisse.md) zeigt Konfiguration und Übergaben; der [Umsetzungsplan](specs/04-architektur-und-plan.md) beschreibt Abhängigkeiten und Billing-Blocker.

Dieses Repository enthält noch keine ausführbare Pipeline. `foundry run` ist ein Entwurf, keine Installations- oder Startanweisung.

## Lokale Testdaten

Es gibt noch keine lauffähige Build-Pipeline, Konten oder erzeugte Testartefakte.
Der Spezifikationsstand ist in [docs/local-demo.md](docs/local-demo.md)
festgehalten.

## Engineering-Leitfaden und Agenten

- [Engineering- und Spezifikationsleitfaden](docs/engineering-guide.md)
- [Agent-Anweisungen](AGENTS.md)
- [Skills](.agents/skills/) und [Agents](.agents/agents/)
