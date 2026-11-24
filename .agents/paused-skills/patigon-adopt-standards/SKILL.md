---
name: patigon-adopt-standards
description: Bringt ein bestehendes Patigon-Repo auf die gemeinsamen Standards. Prüft zuerst den Stand, erzeugt den allgemeinen Teil der AGENTS.md mit dem Projektteil darunter, macht CLAUDE.md zum Symlink und ergänzt fehlende Start- und Stopp-Skripte, CI und Prüfplan, Storybook-Port, Env-Übernahme und Git-Regeln. Hält den Übernahmestand im Management-Vault fest.
---

# Patigon-Standards in ein bestehendes Repo übernehmen

**Status:** pausiert. Verwende diesen Skill auf ausdrücklichen Auftrag für
bestehende Repos. Für neue Repos gilt
[patigon-new-project](https://github.com/dudodkdkdkd/patigon-private-valuechain/blob/main/patigon-devmanagement/skills/patigon-new-project/SKILL.md). Er wirkt für alle Agentenarten, nutzt nur diese Datei, die
verlinkten Regeln und Skripte und setzt kein bestimmtes Werkzeug voraus.

`<Management>` bezeichnet die Wurzel des lokalen Checkouts von
`patigon-private-valuechain`. Lies vor dem Start den Abschnitt
`Development` in der [AGENTS.md](https://github.com/dudodkdkdkd/patigon-private-valuechain/blob/main/patigon-devmanagement/AGENTS.md), die Vorgabe
[start-und-stop.md](https://github.com/dudodkdkdkd/patigon-private-valuechain/blob/main/patigon-devmanagement/start-und-stop.md), [Tests und Releases](https://github.com/dudodkdkdkd/patigon-private-valuechain/blob/main/docs/Tests%20und%20Releases.md)
und [Lokale Ports](https://github.com/dudodkdkdkd/patigon-private-valuechain/blob/main/docs/Lokale%20Ports.md). Strengere Regeln des Ziel-Repos
bleiben verbindlich und werden nicht überschrieben.

## Ablauf

1. **Bestandsaufnahme ohne Änderung.** Prüfe das Ziel-Repo gegen die Liste unten
   und zeige dem Nutzer eine Tabelle mit den Spalten Standard, Stand und Lücke.
   Stand ist `erfüllt`, `fehlt` oder `weicht ab`. Führe dabei nichts aus, was
   Produktion oder Secrets berührt.
2. **Lücken abstimmen.** Nenne je Lücke die geplante Änderung und frage vor dem
   Schreiben, welche Gruppen du übernehmen sollst. Eine bestehende Anwendung oder
   vorhandene Dateien werden nicht ersetzt, nur ergänzt.
3. **Umsetzen.** Mache pro Gruppe die kleinste passende Änderung. Branch, Commits
   und Merge folgen dem Skill [patigon-git-workflow](../patigon-git-workflow/SKILL.md).
4. **Prüfen.** Führe den Prüfplan des Repos aus und melde das Ergebnis ehrlich.
   Was du nicht ausführen konntest, nennst du ausdrücklich.
5. **Übernahme festhalten.** Trage den Stand im Management-Vault auf der Seite
   [Agentenentwicklung](https://github.com/dudodkdkdkd/patigon-private-valuechain/blob/main/docs/Patigon-Management-Struktur/Entwicklung/Entwicklungsstandards/Agentenentwicklung/Agentenentwicklung.md)
   und ihren Unterseiten `AGENTS-Datei`, `Skills` und `Plugins` ein. Aktualisiere die
   Skill- und Plugin-Einträge, falls sich dort etwas ändert.

## Was geprüft wird

| Standard | Prüfung und Übernahme |
| --- | --- |
| Aufbau der `AGENTS.md` und `CLAUDE.md` | Das Skript `patigon-devmanagement/scripts/sync_standards.py` prüft es, siehe unten. |
| Projektdokumentation | Markdown unter `docs/`, mit `docs/README.md` als Einstieg für GitHub und Obsidian. Bei Code die Auswirkungen in `docs/impact.json` erfassen. |
| Start- und Stopp-Skripte | `scripts/devstart.sh`, `devstop.sh`, `prodstart.sh`, `prodstop.sh` gemäß [start-und-stop.md](https://github.com/dudodkdkdkd/patigon-private-valuechain/blob/main/patigon-devmanagement/start-und-stop.md). Vorhandene Skripte nur anpassen, wo sie vom Standard abweichen, und die Abweichung nennen. |
| Prüfplan und CI | `scripts/verify.sh --profile ci\|fast\|server`, passende GitHub-Actions-Prüfungen und ein Release-Gate vor dem Deploy, siehe [Tests und Releases](https://github.com/dudodkdkdkd/patigon-private-valuechain/blob/main/docs/Tests%20und%20Releases.md). Bestehende Befehle anbinden, keine zweite Testsuite anlegen. |
| Storybook-Port | Bei Weboberfläche ein fester Port aus [Lokale Ports](https://github.com/dudodkdkdkd/patigon-private-valuechain/blob/main/docs/Lokale%20Ports.md) mit `--exact-port`. Native Apps ohne Browser-UI entfallen. |
| Gemeinsame Env | Die tatsächlich benötigten Firmenfelder über [patigon-env-sync](https://github.com/dudodkdkdkd/patigon-private-valuechain/blob/main/patigon-devmanagement/skills/patigon-env-sync/SKILL.md). Reale Werte erscheinen nirgends in Ausgabe oder Dateien. |
| Skills und Plugins | Neue und geänderte Skill-Pakete mit dem [gemeinsamen Skill-Prüfer](https://github.com/dudodkdkdkd/patigon-private-valuechain/blob/main/docs/Plugins%20und%20Werkzeuge.md#skillspector) prüfen. Zentrale Einträge in [Projekt-Skills](https://github.com/dudodkdkdkd/patigon-private-valuechain/blob/main/docs/Projekt-Skills.md) und [Plugins und Werkzeuge](https://github.com/dudodkdkdkd/patigon-private-valuechain/blob/main/docs/Plugins%20und%20Werkzeuge.md) vervollständigen. |
| Git-Regeln | Branch- und Commit-Konvention aus dem Abschnitt `Arbeitsablauf und Git` dem Repo bekannt. Eine Umstellung der Historie findet nicht statt. |

## Aufbau der AGENTS.md

Jede `AGENTS.md` hat oben den allgemeinen Teil zwischen den Markierungen
`patigon-standards`, in allen Repos gleich und erzeugt, darunter den
projektspezifischen Teil. Die ganze Datei hat höchstens 300 Zeilen, der allgemeine
Teil höchstens 250. `CLAUDE.md` ist ein Symlink auf `AGENTS.md`. Schreibe den allgemeinen Teil nie von Hand.

1. Prüfe lesend: `python3 <Management>/patigon-devmanagement/scripts/sync_standards.py <Repo>`.
   Die Ausgabe nennt jede Abweichung.
2. Nach Freigabe: dasselbe mit `--write`. Das Skript fügt den allgemeinen Teil
   hinter der Überschrift ein, der bisherige Inhalt bleibt darunter als Projektteil,
   und es legt den Symlink an. Es löscht und kürzt nichts.
3. Ist der Projektteil länger als erlaubt, melde das und schlage vor, Details in die
   Dokumentation des Repos zu verschieben und von der `AGENTS.md` zu verlinken.
   Kürze nur nach Freigabe und prüfe danach erneut.
4. Hat `CLAUDE.md` eigenen Inhalt, den `AGENTS.md` nicht enthält, bleibt die Datei
   unverändert. Führe den Inhalt nach Rücksprache in den Projektteil über, lösche
   dann `CLAUDE.md` und führe das Skript erneut aus.

## Grenzen

- Kein Deploy, kein Push und kein Merge ohne ausdrücklichen Auftrag.
- Keine Secret-Werte lesen, ausgeben oder committen. Env-Inhalte kommen nur über den Env-Skill.
- Kein Produktions-Stopp und kein `prodstop.sh --volumes`.
- Ein Repo, das nach der Bestandsaufnahme nichts braucht, bleibt unverändert.
