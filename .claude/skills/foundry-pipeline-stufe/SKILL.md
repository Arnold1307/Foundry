---
name: foundry-pipeline-stufe
description: "Pipeline-Stufe, Artefakt oder build.completed in Foundry ändern – foundry.toml, Reihenfolge, Prüfsumme, Image, Bericht."
---

# Pipeline-Stufe und Artefakt

- Reihenfolge und erlaubte Stufen stehen in `STAGES` in `src/foundry/config.py`. Eine rote Stufe sperrt alle folgenden; der Bericht wird trotzdem geschrieben.
- Eine Komponente liefert entweder eine Datei oder ein Image. Ein Muster muss genau einen Treffer haben, sonst ist der Lauf rot.
- Die Prüfsumme eines Ordners hängt von Namen und Inhalt ab. Diese Berechnung bleibt stabil, weil Slipway und Aegis dieselbe Prüfsumme vergleichen.
- `build.completed` entsteht nur bei grünem Lauf mit bekanntem Commit.
- `slsa_level` bleibt `none`, bis es einen echten Herkunftsnachweis gibt.

Fertig, wenn roter Lauf, fehlendes und mehrdeutiges Artefakt getestet sind. Geänderte Felder im Ereignis zuerst in sdlc-contracts anlegen (Schema und Fixture).
