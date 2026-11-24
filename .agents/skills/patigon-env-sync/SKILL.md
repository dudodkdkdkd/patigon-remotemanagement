---
name: patigon-env-sync
description: Übernimmt gemeinsame Patigon-Env-Werte wie Impressum und Kontakt in ein neues oder vorhandenes Projekt. Verwendet private Env-Dateien und vorhandene Vorlagen, bewahrt bestehende Werte und meldet nur Schlüsselnamen.
---

# Gemeinsame Patigon-Env übernehmen

Führe [scripts/sync_env.py](scripts/sync_env.py) mit Python 3 aus. Das Skript
benötigt Python 3.9 oder neuer und keine zusätzlichen Pakete. Es liest dotenv-Zuweisungen als Daten und
führt die Quelldatei nicht aus. Dokumentation und Quellbelege stehen in
[Gemeinsame Env](https://github.com/dudodkdkdkd/patigon-private-valuechain/blob/main/docs/Gemeinsame%20Env.md).

## Quelle und Ziel

- Ermittele den Ziel-Checkout und seine benötigte Env-Vorlage. Eine vorhandene
  `.env.example` ist der Schlüsselvertrag, nicht eine Env-Datei eines fremden Produkts.
- Die Quellenauswahl ist `--source`, dann `PATIGON_SHARED_ENV_FILE`, dann im
  `PATIGON_SECRET_DIR` bzw. benachbarten `secret/` oder `SECRET/`:
  `env.patigon.shared`, ersatzweise `env.patigon`.
- Standardmäßig werden nur deklarierte `IMPRESSUM_*`-Schlüssel aus der festen
  Liste des Skripts übernommen. Die vier Kernfelder sind Name, Straße, PLZ/Ort
  und E-Mail. Optional sind Firma, Telefon, USt-ID, Amtsgericht und HRB.
- Weitere tatsächlich benötigte Schlüssel mit wiederholtem `--include NAME`
  auswählen, sofern die Vorlage sie deklariert. Keine vollständige produktfremde
  Env-Datei kopieren und kein automatisches Präfix-Mapping in öffentliche
  Frontend-Variablen vornehmen. Domains und Zugangsdaten bleiben projektspezifisch.

## Ausführen

Führe die Beispiele aus dem Skill-Ordner aus.

```bash
python3 scripts/sync_env.py --project-dir /pfad/zum/projekt --dry-run
python3 scripts/sync_env.py --project-dir /pfad/zum/projekt
```

Die Pfade im Beispiel sind Eingaben des jeweiligen Auftrags. Relative
`--template`- und `--target`-Pfade beziehen sich auf `--project-dir`.
Für getrennte Backend-/Frontend-Dateien jeweils die passende Vorlage und
Zieldatei angeben, etwa `--template backend/.env.example --target backend/.env`.

Bei einem neuen Projekt mit bereits autorisierter Env-Übernahme direkt schreiben;
der Dry-run ist eine verfügbare Vorschau und kein zusätzlicher Freigabeschritt.
Bestehende nichtleere Zielwerte werden erhalten. `--overwrite` nur verwenden,
wenn die Aufgabe deren Aktualisierung einschließt. Kommentare und nicht
ausgewählte Zielwerte bleiben erhalten. Vorhandene leere Felder werden gefüllt.

Das Skript verweigert versionierte oder nicht ignorierte Env-Ziele in Git-Repos,
das Überschreiben von Vorlagen und Zielen außerhalb des Projekts. Vor einer neuen
Env-Datei passende Ignore-Regeln anlegen, z. B. `.env`, `.env.*` und danach
`!.env.example` bzw. die projektspezifischen Vorlagen-Ausnahmen. Es schreibt
atomar mit Modus 600. Mehrzeilige oder interpolierte ausgewählte Quellwerte
müssen vorher als literale einzelne dotenv-Zuweisung bereitgestellt werden;
fehlende erforderliche Kernwerte führen vor dem Schreiben zu einem Fehler.

Prüfe nach der Übernahme die Verwendung im Projekt: erwartet die Anwendung
genau diese Variablennamen und werden Kontakt-/Impressumsangaben tatsächlich
ausgegeben? Nutze den bestehenden Konfigurationsweg. Übernommene Werte nicht in
Logs, Screenshots, Commits oder Dokumentation ausgeben. Berichte nur Quelle,
Ziel, übernommene/erhaltene Schlüssel und noch fehlende Angaben.
