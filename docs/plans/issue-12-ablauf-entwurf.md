# Issue #12 – Ablaufentwurf für den iPhone-Kurzbefehl

Status: Überarbeiteter Entwurf nach Rückmeldung. Umsetzung erst nach
ausdrücklicher Freigabe.

## Grundregeln

- Es erscheinen nur sichtbare Moodle-Aktivitäten. Die versteckte Vorlage wird
  nicht angeboten.
- Vorgänge werden nach Kursreihenfolge beziehungsweise aufsteigender CMID
  sortiert angezeigt.
- Beim Weg über `Vorgänge` wird immer genau ein Vorgang ausgewählt.
- Beim Weg über `Schüler` wird immer genau ein Schüler ausgewählt.
- Die jeweils folgende Arbeitsliste ist immer eine Mehrfachauswahl, auch wenn
  sie nur einen offenen Eintrag enthält.
- `OK` übernimmt die Auswahl. Neue Abschlüsse werden sofort geschrieben.
- Nur das Entfernen bereits gesetzter Abschlüsse verlangt eine Bestätigung.
- Nach jeder Übernahme erscheint die vollständige Liste mit aktuellem Status
  erneut. Erst `OK` ohne Änderung beendet den Kurzbefehl regelhaft.
- Stundenraster und Teilgruppen sind nicht Bestandteil dieses Ablaufs.

## Startmenü

1. Vorgänge
2. Schüler
3. Neuer Vorgang

Ein Antippen führt jeweils direkt in das nächste Menü.

## Weg 1: Vorgänge

1. Der Kurzbefehl zeigt die sichtbaren Vorgänge als einfache Liste.
2. Die Lehrkraft tippt genau einen Vorgang an.
3. Der Kurzbefehl zeigt sofort die **offenen Schüler** dieses Vorgangs als
   Mehrfachauswahl.
4. Die Lehrkraft markiert einen oder mehrere Schüler und tippt `OK`.
5. Für diese Schüler werden die Abschlüsse ohne weitere Nachfrage gesetzt.
6. Danach erscheint die vollständige, alphabetisch sortierte Schülerliste:
   offene und erledigte Schüler zusammen.

### Vollständige Schülerliste und weitere Änderungen

1. Bereits erledigte Schüler sind in der vollständigen Liste ausgewählt.
2. Die Lehrkraft kann weitere Schüler auswählen oder Auswahlen entfernen.
3. Mit `OK` ermittelt der Kurzbefehl die Änderungen seit der vorherigen
   Anzeige.
4. Neu ausgewählte Schüler werden sofort als erledigt gesetzt.
5. Für Schüler, deren Auswahl entfernt wurde, erscheint eine Bestätigung mit
   ihren Namen, zum Beispiel: „Abschluss entfernen für Anna Beispiel und Ben
   Muster?“
6. Die Buttons heißen `Entfernen` und `Nicht entfernen`.
7. Beide Buttons führen zurück zur vollständigen Schülerliste:
   - `Entfernen`: mit den nun entfernten Abschlüssen.
   - `Nicht entfernen`: ohne diese Entfernung.
8. Wird in der vollständigen Liste nichts verändert und `OK` gewählt, endet
   der Kurzbefehl.

## Weg 2: Schüler

1. Der Kurzbefehl zeigt die vollständige, alphabetisch sortierte Schülerliste
   als einfache Liste.
2. Die Lehrkraft tippt genau einen Schüler an.
3. Danach stehen zwei Ansichten zur Wahl:
   - Offene Vorgänge
   - Alle Vorgänge
4. Beide Ansichten sind nach Kursreihenfolge beziehungsweise CMID sortiert.

### Offene Vorgänge

1. Die offenen, sichtbaren Vorgänge erscheinen immer als Mehrfachauswahl.
2. Die Lehrkraft markiert einen oder mehrere Vorgänge und tippt `OK`.
3. Die neuen Abschlüsse werden sofort gesetzt.
4. Danach erscheint die Ansicht `Alle Vorgänge` mit offenem und erledigtem
   Status.

### Alle Vorgänge und weitere Änderungen

1. Bereits erledigte Vorgänge sind ausgewählt.
2. Die Lehrkraft kann Vorgänge hinzufügen oder abwählen.
3. Mit `OK` werden neue Abschlüsse sofort gesetzt.
4. Für abzuwählende, bereits erledigte Vorgänge erscheint eine Bestätigung mit
   den Namen der betroffenen Vorgänge.
5. Die Buttons heißen `Entfernen` und `Nicht entfernen`.
6. Beide Buttons führen zurück zur Ansicht `Alle Vorgänge` mit dem dann
   aktuellen Status.
7. `OK` ohne Änderung beendet den Kurzbefehl.

## Kennzeichnung von Änderungen

Seit der vorherigen Anzeige geänderte Einträge sollen sichtbar markiert sein:

- grün: in diesem Durchlauf als erledigt hinzugefügt;
- rot: in diesem Durchlauf wieder geöffnet beziehungsweise entfernt.

Die Standardaktion „Aus Liste auswählen“ von Apple Kurzbefehle unterstützt
keine farbigen Hintergründe pro Zeile. Falls die iPhone-Version dies nicht
anders ermöglicht, verwendet der Kurzbefehl als verständliche Ersatzanzeige
farbige Symbole im Namen, etwa `🟩` für hinzugefügt und `🟥` für entfernt. Die
Funktion und die wiederholte Kontrollansicht bleiben davon unberührt.

## Späterer Ablauf: Neuer Vorgang

`Neuer Vorgang` wird erst umgesetzt, wenn die oben beschriebenen beiden
Arbeitswege zuverlässig laufen. Er wird aber bereits mitgeplant und richtet
sich nach den vorhandenen Entscheidungen aus #10:

1. Die versteckte Moodle-Aufgaben-Vorlage wird intern bestimmt.
2. Sie wird in den vorgesehenen Kursabschnitt kopiert.
3. Der Vorgangstitel wird gesetzt.
4. Die neue Aufgabe wird sichtbar geschaltet.
5. Der Abschluss bleibt als von Lehrkräften überschreibbarer Moodle-
   Aktivitätsabschluss konfiguriert.

Die Vorlage bleibt dabei verborgen und wird nie in einer Auswahl angezeigt.
