---
name: patigon-new-project
description: Legt ein neues Patigon-Projekt an oder vervollständigt dessen Grundgerüst mit Dev-/Prod-Einstiegen, CI und Testprofilen, eindeutiger Storybook-Portnummer, gemeinsamen Env-Werten und GitHub-Dokumentationsverweisen.
---

# Neues Patigon-Projekt

Verwende den vorhandenen Management-Checkout `patigon-private-valuechain` als
Quelle. Löse Skill-Symlinks zuerst auf. Bei einer Repo-Kopie des Skills liegt
der Management-Checkout neben dem Produkt-Checkout. Prüfe dort
`patigon-devmanagement/AGENTS.md` und verwende die aktuellen Entwicklungsregeln
aus diesem Checkout. Die GitHub-Verweise führen zu den
[Entwicklungsregeln](https://github.com/dudodkdkdkd/patigon-private-valuechain/blob/main/patigon-devmanagement/AGENTS.md), dem
[Portverzeichnis](https://github.com/dudodkdkdkd/patigon-private-valuechain/blob/main/docs/Lokale%20Ports.md) und dem
[Projektindex](https://github.com/dudodkdkdkd/patigon-private-valuechain/blob/main/docs/PROJECTS_INDEX.md).
Für CI und Deployment gilt zusätzlich
[Tests und Releases](https://github.com/dudodkdkdkd/patigon-private-valuechain/blob/main/docs/Tests%20und%20Releases.md).

## Projekt anlegen

- Ermittle Name, Zweck, Zielordner und Oberflächentyp aus dem Auftrag. Nutze einen
  vorhandenen Checkout und dessen Regeln, falls das Projekt bereits existiert.
  Lege neue Produktordner neben dem Management-Repo an. Eine bestehende Anwendung
  oder andere Dateien werden nicht durch ein neues Grundgerüst ersetzt.
- Übernimm einen ausdrücklich gewählten Stack. Fehlt er, wähle anhand des
  Produkts und vorhandener passender Patigon-Projekte einen kleinen geeigneten
  Einstieg. Capentials Infrastruktur ist kein allgemeiner Pflicht-Stack.
- Erstelle bzw. ergänze `README.md`, projektspezifische `AGENTS.md`, `.gitignore`,
  eine `.env.example` ohne echte Werte und ausführbare `scripts/devstart.sh` und
  `scripts/prodstart.sh`. Diese beiden Skripte sind die dokumentierten Einstiege;
  sie müssen die tatsächlich angelegte Anwendung starten bzw. deren Deployment
  ausführen. Leere Erfolgsmeldungen gelten nicht als Implementierung.
- Halte im Produkt-README die konkreten lokalen Voraussetzungen und
  Start- und Prüfbefehle fest. Falls das Projekt Plugins, MCP-Server oder
  Editor-Erweiterungen braucht, dokumentiere dort Zweck, Bezeichnung,
  Einrichtung und Prüfung.
- Lege `docs/README.md` als Einstieg in die Markdown-Projektdokumentation an.
  `docs/` ist in Obsidian als Vault zu öffnen. Halte bei Code die betroffenen
  Stellen in `docs/impact.json` nach dem
  [Dokumentationsstandard](https://github.com/dudodkdkdkd/patigon-private-valuechain/blob/main/docs/Dokumentationsstandard.md) fest.
- Für Webanwendung, Webfrontend oder vergleichbare Browser-UI: Vergib im
  Portverzeichnis zuerst die nächste freie Nummer und den zugehörigen eindeutigen
  Storybook-Port. Prüfe Register und lokale Belegung. Richte Storybook passend zum
  gewählten Stack ein, einschließlich einer tatsächlich ladbaren ersten Story.
  Der reguläre Startbefehl setzt den zugewiesenen Port und `--exact-port`; bei
  Konflikten darf er nicht ausweichen. Bei nativen Apps ohne Browser-UI entfällt das.

## CI und abgesicherten Releasepfad einrichten

- Lege passende GitHub-Actions-Prüfungen für den tatsächlichen Repo-Inhalt an,
  bevor das Projekt erstmals veröffentlicht bzw. deployed wird. Echte Tests und
  erforderliche Builds/Typ-/Lint-Prüfungen anlegen; keine stets grünen Platzhalter.
- Binde CI und lokale Ausführung an denselben versionierten Prüfplan, mit
  `scripts/verify.sh --profile ci|fast|server` als Einstieg. Die Profile steuern
  Parallelität, geeignete Laufzeit-Timeouts und Ressourcen; Pflichtprüfungen,
  Assertions, Plattformabdeckung und Qualitätsgrenzen bleiben gleich.
- Bindet das Repo Skills ein, prüfe neue und geänderte Skill-Pakete mit
  dem [gemeinsamen Skill-Prüfer](https://github.com/dudodkdkdkd/patigon-private-valuechain/blob/main/docs/Plugins%20und%20Werkzeuge.md#skillspector).
- `fast` nutzt verfügbare Rechnerkapazität. `server` führt schwere Phasen und
  Worker seriell aus, limitiert auch Builder, Compiler, Browser und Hilfsdienste
  wirksam und prüft freie Kapazität plus Produktionsreserve. Werte aus bestehenden
  Projekten nicht ungeprüft als Budget für ein neues Projekt übernehmen.
- Verbinde Deploy-Workflow und direkten `prodstart.sh`-Einstieg mit einem
  SHA-gebundenen, vertrauenswürdigen Release-Nachweis. Fehlt ein vollständiger
  zulässiger CI-Nachweis, muss der Serverpfad vor Produktionsänderungen alle
  Pflichtprüfungen isoliert nachholen. Ein direkter Aufruf darf bekannte rote
  Tests oder die Nachweisprüfung nicht umgehen. Unbekannte Fehler, Abbruch,
  fehlende Pflicht-Jobs und echte Testfehler blockieren; erlaubte Infrastruktur-
  Fallbacks ausdrücklich erkennen, nicht pauschal jeden Actions-Fehler ignorieren.
- Auf dem gemeinsamen VPS müssen alle Repo-Runner und manuellen Releasepfade
  dieselbe hostseitige Sperre für schwere Prüfung, Build und Deploy verwenden.
  GitHub-Concurrency innerhalb eines Repos allein reicht nicht aus. Tests verwenden
  eigene Checkouts und synthetische Daten; Bereinigung gehört zum Erfolgsnachweis.

Übernimm diese Vorgaben auch in die projektspezifischen Regeln und README.
Die genaue Gestaltung hängt vom Stack und Releaseziel ab; die maßgeblichen
Entscheidungen und der Unterschied zu bestehenden Implementierungen stehen in
[Tests und Releases](https://github.com/dudodkdkdkd/patigon-private-valuechain/blob/main/docs/Tests%20und%20Releases.md).

## Gemeinsame Konfiguration übernehmen

Nutze den mitgelieferten Skill [patigon-env-sync](../patigon-env-sync/SKILL.md)
und dessen [Sync-Skript](../patigon-env-sync/scripts/sync_env.py). Die Quelle ist vorrangig
`secret/env.patigon.shared`, sonst die vorhandene Firmenkonfiguration
`secret/env.patigon`; explizite Quellen haben Vorrang.

- Neue `.env.example`-Dateien enthalten die tatsächlich benötigten gemeinsamen
  Felder, insbesondere `IMPRESSUM_NAME`, `IMPRESSUM_STRASSE`,
  `IMPRESSUM_PLZ_ORT`, `IMPRESSUM_EMAIL`. Weitere bekannte Firmenfelder nur
  ergänzen, wenn die Anwendung sie verwendet.
- Kopiere das Sync-Skript in das neue Repo nach `scripts/sync_shared_env.py`,
  damit Start und Einrichtung ohne installierten Management-Skill funktionieren.
  Der Dev-Einstieg ruft es bei fehlender lokaler Env-Datei mit der passenden
  Projektwurzel, Vorlage und Zieldatei auf. Eine vorhandene gültige lokale
  Konfiguration bleibt verwendbar, auch wenn der Secret-Checkout gerade fehlt.
- Starte die Übernahme direkt im autorisierten neuen Projekt. Meldungen enthalten
  nur Dateipfade und Schlüsselnamen. Fehlende Angaben werden benannt und bleiben
  offen; keine Firmen-, Kontakt- oder Registerangaben erfinden.
- Verwende die Werte in den tatsächlichen Kontakt-/Impressumsoberflächen oder der
  passenden Runtime-Konfiguration. Das Kopieren einer ungenutzten `.env` erfüllt
  die Integration nicht. Backend-Geheimnisse erhalten keine öffentlichen
  Frontend-Präfixe. Die Übernahme ist keine rechtliche Vollständigkeitsprüfung.
- Ignoriere reale `.env`-Dateien in Git, behalte die Vorlage versioniert und setze
  reale Zieldateien auf Modus 600. Projektspezifische Domains, Datenbankzugänge,
  OAuth-, Zahlungs- und Runner-Zugangsdaten aus anderen Projekten nicht pauschal
  übernehmen. Zusätzlich benötigte Schlüssel werden bewusst ausgewählt.

## Abschließen

Prüfe die Startbefehle und alle drei Testprofile mit den zum gewählten Stack
passenden Checks. Prüfe den Release-Entscheidungspfad mit synthetischen Nachweisen:
korrekter SHA, falscher/veralteter SHA, erlaubter Infrastrukturfehler, echter
Testfehler, direkter Aufruf ohne Nachweis sowie Ressourcenmangel. Erwarte bei
fehlender Freigabe einen Abbruch vor Produktionsänderungen. Bei Web-UI
prüfe zusätzlich Storybook-Build, richtige Portnummer und Abbruch bei belegtem
Port. Starte dabei keinen Produktionsdeploy als bloßen Funktionstest.

Ergänze Projektindex, Portverzeichnis und Dokumentationslinks im Management-Repo.
Wenn das Projekt Skills oder Plugins mitbringt oder einrichtet, ergänze die
zentralen Verzeichnisse [Projekt-Skills](https://github.com/dudodkdkdkd/patigon-private-valuechain/blob/main/docs/Projekt-Skills.md)
und [Plugins und Werkzeuge](https://github.com/dudodkdkdkd/patigon-private-valuechain/blob/main/docs/Plugins%20und%20Werkzeuge.md)
um die jeweils zutreffenden Einträge.
Andere Repositories werden mit tatsächlichem Owner, Branch und Dateipfad auf
GitHub verlinkt. Ein neu erstelltes lokales Projekt hat erst nach einer
autorisierten Veröffentlichung eine bestätigte GitHub-Adresse; nichts erfinden.
Erstelle ein GitHub-Repo oder veröffentliche Änderungen, wenn dies zum Auftrag
gehört. Berichte Projektpfad, Startbefehle, Storybook-Nummer/Port, übernommene
Schlüsselnamen und noch fehlende Konfiguration.
