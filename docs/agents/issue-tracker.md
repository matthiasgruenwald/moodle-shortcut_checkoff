# Issue tracker: GitHub

Issues und PRDs für dieses Repository liegen als GitHub-Issues im privaten Repository `matthiasgruenwald/Abhaklisten`. Für alle Vorgänge wird die GitHub-CLI `gh` verwendet.

## Konventionen

- **Issue anlegen**: `gh issue create --title "…" --body "…"`
- **Issue lesen**: `gh issue view <nummer> --comments`
- **Issues auflisten**: `gh issue list --state open`
- **Kommentieren**: `gh issue comment <nummer> --body "…"`
- **Labels bearbeiten**: `gh issue edit <nummer> --add-label "…"` bzw. `--remove-label "…"`
- **Schließen**: `gh issue close <nummer> --comment "…"`

## Pull Requests als Triage-Oberfläche

**Externe Pull Requests sind keine Arbeitsanfragen.**

## Wenn ein Skill vom Issue-Tracker spricht

Erstelle bzw. bearbeite ein GitHub-Issue im Repository `matthiasgruenwald/Abhaklisten`.

## Wayfinding-Vorgänge

- **Karte**: ein Issue mit dem Label `wayfinder:map`, das Ziel, Notizen, Entscheidungen und Nebel dokumentiert.
- **Unterticket**: ein Issue, das als GitHub-Sub-Issue mit der Karte verknüpft wird und eines der Labels `wayfinder:research`, `wayfinder:prototype`, `wayfinder:grilling` oder `wayfinder:task` trägt. Wenn GitHub-Sub-Issues nicht verfügbar sind, verweist das Ticket auf die Karten-Issue und wird in deren Aufgabenliste geführt.
- **Abhängigkeit**: GitHubs native Issue-Abhängigkeiten; falls nicht verfügbar, eine Zeile `Blocked by: #…` im Ticket.
- **Frontier**: offene, nicht zugewiesene Untertickets ohne offene Blocker.
- **Übernahme**: Vor Beginn wird das Ticket dem bearbeitenden Konto zugewiesen.
- **Auflösung**: Ergebnis kommentieren, Ticket schließen und in der Karte mit einem knappen Link in „Entscheidungen bisher“ vermerken.
