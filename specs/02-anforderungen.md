# Foundry 02: Anforderungen und Akzeptanzkriterien

> Umsetzungsstand 22.12.2026: Diese Spec beschreibt das Zielbild. Version 0.1.0 setzt einen Teil davon als Kommandozeile um, siehe [README](../README.md#grenzen).

Status: Entwurf · 12.12.2026

## Anforderungen

- **A-1 Pipeline-Datei je Repo.** `foundry.toml` im Repo-Wurzelordner beschreibt Komponenten (`backend`, `frontend`, …), Sprache, Bau-Befehl, Artefakttyp (`image`, `jar`, `wheel`, `static`), Pfadfilter und Crucible-Stufen. Keine Logik, nur Deklaration.
- **A-2 Lokal gleich CI.** `foundry run [--stage <name>]` führt die Pipeline lokal aus, mit denselben Schritten, Toolchains und Ergebnissen wie in der CI. Die CI-Workflows rufen ausschließlich `foundry run` auf. Abweichungen zwischen lokal und CI sind ein Fehler der Foundry.
- **A-3 Feste Stufenfolge.** `prepare` (Toolchain, Abhängigkeiten) → `build` → `test:unit` → `test:service` → `test:contract` (Crucible) → `scan` (Aegis) → `package` (Image, SBOM) → `attest` → `publish` → `test:e2e` (Crucible, gegen das gebaute Artefakt) → `report`. Jede Stufe hat einen eigenen Status. Eine rote Stufe stoppt die Folgestufen; `report` läuft immer.
- **A-4 Toolchain an einer Stelle.** Java über Maven-Toolchains/`.sdkmanrc` oder `<maven.compiler.release>` plus `.java-version`, Node über `.nvmrc`, Python über `.python-version`. Monorepo-Workflows können für ein Unterprojekt per `node-version-file` dessen eigene `.nvmrc` nutzen. `foundry doctor` prüft explizit referenzierte Node-Versionsdateien und meldet fehlende oder widersprüchliche Angaben; die CI nutzt genau diese Version.
- **A-5 Ein Artefakt je Commit.** Ein Image wird je Commit und Komponente genau einmal gebaut und mit Digest veröffentlicht. Tags: `sha-<kurz>`, bei Release zusätzlich `<semver>`. Tags sind nie die Identität; Folgeschritte arbeiten mit dem Digest.
- **A-6 SBOM.** Je Artefakt eine CycloneDX-1.6-SBOM (Java: `cyclonedx-maven-plugin`, Node: `@cyclonedx/cyclonedx-npm`, Python: `cyclonedx-py`, Image: Syft). Die SBOM wird als Attestation an das Image gehängt und als Datei archiviert.
- **A-7 Provenance SLSA Build L3.** In der CI erzeugt der wiederverwendbare Foundry-Workflow die Provenance mit `actions/attest-build-provenance` (Sigstore, schlüssellos). Lokal erzeugte Artefakte erhalten keine Provenance und sind für `staging`/`production` nicht zulässig (Slipway prüft).
- **A-8 Versionierung.** SemVer-Tags `vX.Y.Z`; Changelog nach „Keep a Changelog“; `foundry release` prüft, dass der Changelog-Eintrag zur Version existiert, und setzt den Tag. Conventional Commits sind empfohlen, nicht Pflicht.
- **A-9 Ereignis `build.completed`.** Nach `publish` meldet die Foundry je Artefakt: `artifact_digest`, Image-Name, `commit`, Repo, Komponente, Version, SBOM-Ort, Provenance-Ort, SLSA-Stufe (`L3` in CI, `none` lokal), Stufenstatus, Dauer, `spec_ref`/`task_ref` falls aus Commit-Trailern (`Spec-Ref:`, `Task-Ref:`) ermittelbar.
- **A-10 CI-Hygiene.** `foundry lint-ci` prüft: alle Actions per SHA gepinnt (Kommentar mit Version), `permissions:` minimal je Job, `actionlint` ohne Befund, keine `pull_request_target` mit Checkout von Fremdcode, `concurrency` mit Abbruch alter Läufe.
- **A-11 Kostenbudget.** Pfadfilter je Komponente, Abhängigkeits- und Build-Cache, E2E nur auf `main` und Release-Branches, Minutenbericht je Repo und Monat. Bei Billing-Sperre meldet die CI-Hülle einen klaren Hinweis auf `foundry run` lokal (Skill `github-actions-sparen`).
- **A-12 Selbstgehosteter Runner (Option).** Dokumentierter Weg für einen selbstgehosteten, ephemeren Runner (ein Job je Runner), falls die Billing-Sperre bleibt. Provenance-Stufe dann `L2` (Runner nicht vom Anbieter gehärtet) – im Ereignis ehrlich ausgewiesen.

## Akzeptanzkriterien

### AK-1
- **Gegeben** ein Repo mit `foundry.toml` und ohne Netz zu GitHub
- **Wenn** `foundry run` lokal läuft
- **Dann** durchläuft es alle Stufen bis `package`, und die Testzähler entsprechen denen eines CI-Laufs auf demselben Commit
- **Kritisch** ja

### AK-2
- **Gegeben** ein CI-Lauf auf `main`
- **Wenn** er grün endet
- **Dann** gibt es genau ein Image je Komponente, `gh attestation verify <digest> --signer-workflow <foundry-bau-workflow>` ist erfolgreich, und eine SBOM-Attestation hängt am Image
- **Kritisch** ja

### AK-3
- **Gegeben** ein Repo mit `.java-version` 25 und einer CI-Matrix mit JDK 21
- **Wenn** `foundry doctor` läuft
- **Dann** meldet es den Widerspruch mit Datei und Zeile

### AK-4
- **Gegeben** ein Workflow mit `uses: actions/checkout@v4`
- **Wenn** `foundry lint-ci` läuft
- **Dann** meldet es fehlendes SHA-Pinning

### AK-5
- **Gegeben** ein grüner Lauf
- **Wenn** `publish` endet
- **Dann** liegt in company-mcp genau ein `build.completed` je Artefakt mit Digest, SBOM- und Provenance-Ort

### AK-6
- **Gegeben** die Stufe `test:contract` ist rot
- **Wenn** die Pipeline weiterläuft
- **Dann** werden `package`, `attest` und `publish` nicht ausgeführt, `report` läuft und nennt die rote Stufe
