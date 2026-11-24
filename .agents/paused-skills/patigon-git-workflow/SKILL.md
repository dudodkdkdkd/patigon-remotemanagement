---
name: patigon-git-workflow
description: Führt eine Änderung in einem Patigon-Repo nach dem gemeinsamen Arbeitsablauf aus. Wählt direkten Weg oder kurzlebigen Branch, schreibt Commits im Conventional-Commits-Format, lässt Prüfplan und KI-Review vor dem Merge laufen und merged erst nach Zustimmung des Nutzers.
---

# Patigon Arbeitsablauf und Git

**Status:** pausiert. Verwende diesen Skill auf ausdrücklichen Auftrag. Der Skill setzt den beschlossenen
Abschnitt [Arbeitsablauf und Git](https://github.com/dudodkdkdkd/patigon-private-valuechain/blob/main/patigon-devmanagement/AGENTS.md#beschlossen-arbeitsablauf-und-git)
um. Die Regel steht in `AGENTS.md`; dieser Skill wiederholt sie nicht, sondern
führt sie aus. Lies zuerst den aktuellen Abschnitt, bevor du handelst. Gilt in
der Projekt-`AGENTS.md` eine strengere Regel, hat sie Vorrang. Der Skill wirkt
für alle Agentenarten und setzt kein bestimmtes Werkzeug voraus.

## Ablauf

1. **Einordnen.** Ändert die Arbeit nur Dokumentation oder reine Tests und
   Fixtures, ist der direkte Weg auf `main` zulässig. Alles andere, auch
   `prodstart.sh`, Workflows und Compose-Dateien, geht über einen Branch. Im
   Zweifel den Branch-Weg nehmen und die Einordnung kurz nennen.
2. **Branch anlegen.** Vom aktuellen `main` als `typ/kurzbeschreibung`. Ein vom
   Werkzeug vergebenes Präfix wie `codex/` oder `claude/` bleibt erlaubt. Prüfe
   vorher, ob schon mehr als drei Branches aktiv sind, und nenne sie dem Nutzer.
3. **Committen.** `typ(bereich): beschreibung` auf Englisch mit `feat`, `fix`,
   `docs`, `chore`, `ops`, `test`, `refactor` oder `security`. Der Betreff steht
   im Imperativ und ist höchstens 72 Zeichen lang. Der Text erklärt das Warum, wenn
   es nicht offensichtlich ist. Committe kleine, in sich schlüssige Schritte.
4. **Prüfen.** Führe `scripts/verify.sh --profile fast` aus. Hat das Repo es noch
   nicht, nutze den dokumentierten Prüfbefehl aus dem README und sage, dass die
   Anbindung fehlt. Eine rote Prüfung blockiert den Merge. Ein grüner Lauf an einem
   der drei Orte genügt: lokal, auf einem GitHub-Runner oder auf dem VPS.
5. **Reviewen.** Lasse den Diff gegen `main` mit dem im Agenten verfügbaren
   Review-Werkzeug prüfen, zum Beispiel `/code-review` in Claude Code oder
   `/review` in Codex. Gibt es keines, lies ihn selbst Zeile für Zeile.
   Nenne dem Nutzer die Funde, auch die offenen.
6. **Mergen nur nach Zustimmung.** Frage den Nutzer mit dem Prüfergebnis und dem
   Review-Stand. Merge mit einem Merge-Commit, die Commits des Branches bleiben
   erhalten. Lösche den Branch nach dem Merge.

## Grenzen

- Pushe, merge und deploye nur auf ausdrücklichen Auftrag.
- Kein `--no-verify`, kein Force-Push auf `main`, keine übersprungenen Prüfungen.
- `[skip ci]` ist erlaubt, wenn der Prüfplan schon an einem der drei Orte grün
  war. Der Release-Nachweis für den Deploy-Commit bleibt davon unberührt.
- Ein Deploy richtet sich nach dem Release-Gate in
  [Tests und Releases](https://github.com/dudodkdkdkd/patigon-private-valuechain/blob/main/docs/Tests%20und%20Releases.md), nicht nach diesem Skill.
- Project Ops Watch folgt seiner eigenen Policy und nicht diesem Skill.
