# Einstieg in Foundry

Derselbe Befehl lokal und in der CI. Und ein Prüfer, der unsichere Workflows nicht nur meldet, sondern pinnt.

1. Die Demo starten: `python demo/run_demo.py`. Sie zeigt den guten und den schlechten Fall.
2. Das Werkzeug auf ein eigenes Repo loslassen: `foundry lint-ci .`.
3. Bei Interesse in die CI nehmen, siehe [README](README.md#in-github-actions).

Was Foundry nicht kann, steht im [README unter Grenzen](README.md#grenzen).

## Aufbau

Code in `src/foundry/`, Tests in `tests/`:

- `build_events.py`: build.completed je Artefakt. Lokale Läufe weisen ehrlich `slsa_level: none` aus.
- `cli.py`: Eine Pipeline, lokal und in CI. Exit-Codes: 0 in Ordnung, 1 Befund, 2 Fehler.
- `config.py`: foundry.toml lesen. Die Datei beschreibt nur, sie enthält keine Logik.
- `doctor.py`: Findet widersprüchliche Toolchain-Angaben, bevor es die CI tut.
- `events.py`: Ereignisse im Umschlag sdlc-event/v1. Werkzeuge schreiben JSON-Zeilen; gesendet wird getrennt.
- `lint.py`: Regeln für GitHub-Workflows, mit Reparatur für ungepinnte Actions.
- `pipeline.py`: Stufen in fester Reihenfolge ausführen. Eine rote Stufe stoppt alles danach, der Bericht kommt immer.

Die [Specs](specs/) beschreiben das Zielbild und sind weiter gefasst als der Code. Regeln für Änderungen stehen im
[Engineering-Leitfaden](docs/engineering-guide.md).
