# Foundry: Engineering- und Spezifikationsleitfaden

## Zweck und aktueller Stand

Foundry beschreibt Builds, CI und Artefakte innerhalb der SDLC-Plattform. Das Repository ist laut [README](../README.md) ein Spezifikationsentwurf ohne ausführbaren Build-Service. Aussagen in den Specs sind daher Zielverhalten und kein Nachweis bereits laufender Pipelines.

## Verbindliche Dokumente

Die vier Dokumente in [`specs/`](../specs/) definieren den Entwurf:

1. [Vision und Abgrenzung](../specs/01-vision-und-abgrenzung.md) grenzt Verantwortung und Nicht-Ziele ab.
2. [Anforderungen](../specs/02-anforderungen.md) enthält das erwartete Build-/CI-Verhalten.
3. [Schnittstellen und Ereignisse](../specs/03-schnittstellen-und-ereignisse.md) beschreibt Integrationsverträge.
4. [Architektur und Plan](../specs/04-architektur-und-plan.md) hält Zielarchitektur und offene Arbeit fest.

Die [Projektübersicht](overview.svg) visualisiert den Kontext, ersetzt aber keine normative Anforderung.

## Änderungsablauf

1. Alle vier Specs lesen und betroffene Build-, CI- und Artefaktanforderungen bestimmen.
2. Bestehende IDs und Begriffe beibehalten; Anforderungen, Verträge und Architektur gemeinsam anpassen.
3. Artefaktidentität, Herkunft, Aufbewahrung und Fehlerpfade nur soweit spezifizieren, wie die Quellen es belegen; offene Punkte ausdrücklich markieren.
4. Nicht behaupten, dass Pipelines, Registry, Runner oder veröffentlichte Artefakte bereits existieren.
5. Markdown-Links prüfen und `git diff --check` ausführen. Ein ausführbarer Build ist in diesem Repository nicht vorhanden.

## Abgrenzung

Der aktuelle lokale Umfang steht in [local-demo.md](local-demo.md). Build-Ausführung und Release-Freigabe sind getrennte Verantwortlichkeiten; verweise bei Schnittstellenänderungen auf die jeweiligen Nachbar-Specs, statt deren Verhalten hier zu duplizieren.

