---
name: foundry-lint-regel
description: "Regel für foundry lint-ci oder doctor ergänzen oder ändern – Workflow-Sicherheit, Action-Pinning, Rechte, Zeitlimit, Versionswiderspruch, Fehlalarm."
---

# Lint-Regel

1. Die Gefahr in einem Satz festhalten: Welcher Workflow erlaubt welchen Angriff oder Ausfall?
2. Zwei Workflows als Test in `tests/test_foundry.py`: einer löst die Regel aus (Datei und Zeile geprüft), einer ist ähnlich, aber sauber.
3. Regel in `check()` in `src/foundry/lint.py` ergänzen. Versionsvergleiche gehören in `src/foundry/doctor.py`. Code in Großbuchstaben, Meldung mit Abhilfe.
4. Stufe wählen: Fehler bei Sicherheitslücken, Warnung bei Betriebsrisiken.
5. Shell-Injektion nur im `run`-Block melden. Der Umweg über `env:` ist die richtige Lösung und bleibt ohne Fund.
6. Autofix nur, wenn das Ergebnis eindeutig ist. `pin()` löst Tags auf den Commit auf und erhält Zeilenenden, Kommentare und Anführungszeichen.

Fertig, wenn `foundry lint-ci` auf diesem Repo selbst keinen neuen Fund meldet, den du nicht erklären kannst.
