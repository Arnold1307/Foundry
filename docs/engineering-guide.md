# Foundry: Engineering- und Spezifikationsleitfaden

## Zweck und aktueller Stand

Foundry ist ein Kommandozeilen-Werkzeug in Python (`src/foundry/`) mit Tests und Demo. Die Specs beschreiben ein weiter gefasstes Zielbild. Was davon fehlt oder bewusst anders gelöst ist, steht im [README unter Grenzen](../README.md#grenzen).

## Regeln für den Code

- Python 3.12, so wenig Abhängigkeiten wie möglich. Fertige Werkzeuge aufrufen, nicht nachbauen.
- Neues Verhalten zuerst als Test. `pytest` und `python demo/run_demo.py` müssen grün sein.
- Fehlt ein Beleg, ist das Ergebnis „nicht belegt“, nie „in Ordnung“.
- Fremde Eingaben nie durch eine Shell geben, Geheimnisse und Personendaten nie ausgeben.
- Neue oder geänderte Ereignisse brauchen Schema und Fixture in `sdlc-contracts`.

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
5. Links prüfen, `pytest`, `python demo/run_demo.py` und `git diff --check` ausführen.

## Abgrenzung

Der aktuelle lokale Umfang steht in [local-demo.md](local-demo.md). Build-Ausführung und Release-Freigabe sind getrennte Verantwortlichkeiten; verweise bei Schnittstellenänderungen auf die jeweiligen Nachbar-Specs, statt deren Verhalten hier zu duplizieren.

## Git-Historie und Pull Requests

Für freigegebene Historienbereinigungen gilt die lokale
[Checkliste](../.agents/skills/git-historienbereinigung/SKILL.md): Zugangsdaten zuerst
sperren oder rotieren, Referenzen und Sicherungen prüfen und GitHub-PR-Refs gesondert behandeln.
