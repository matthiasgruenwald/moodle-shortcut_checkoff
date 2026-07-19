# Testprotokoll: Kernpilot für kursweite Vorgänge (#10)

## Testnaht

Realistischer Moodle-Pilotkurs „Abhaklisten“ (Kurs-ID 18), über die Moodle-Weboberfläche.

## Red: Ausgangstest am 19. Juli 2026

1. Als Lehrkraft den Kurs in der Bearbeitungsansicht öffnen.
2. Nach dem Vorgang „Kernpilot #10 – Elternbrief“ suchen.

Erwartung: Der Vorgang existiert mit manuellem Aktivitätsabschluss und ist für
eingeschriebene Schüler sichtbar.

Ergebnis: **fehlgeschlagen** – der Vorgang war nicht vorhanden.

## Green: Einrichtung und nachgewiesene Abläufe

Der Vorgang **„Kernpilot #10 – Elternbrief“** wurde als Moodle-Aufgabe (Kursmodul
852) angelegt. Die Kursmodul-API meldet `visible: 1`,
`visibleoncoursepage: 1` und `completion: 1`; damit ist die Aufgabe im Pilotkurs
als für eingeschriebene Schüler sichtbar konfiguriert und hat manuellen
Aktivitätsabschluss. Die tatsächliche Schüleransicht ist noch nicht geprüft.

Als **Trainer Edit** wurde der Abschluss von **Student Eins** am 19. Juli 2026
um 13:10:00 auf erledigt (`state: 1`) und um 13:10:50 wieder auf offen
(`state: 0`) gesetzt. Moodle gab jeweils `cmid: 852`, `userid: 5`,
`overrideby: 3` und `tracking: 1` zurück. Der abschließende Status ist offen.

Der gefilterte Kurslog enthält für beide Änderungen jeweils:

| Zeitpunkt | handelnde Lehrkraft | betroffener Schüler | Vorgang | Status |
| --- | --- | --- | --- | --- |
| 19. Juli 2026, 13:10:00 | Trainer Edit | Student Eins | Kernpilot #10 – Elternbrief | erledigt |
| 19. Juli 2026, 13:10:50 | Trainer Edit | Student Eins | Kernpilot #10 – Elternbrief | offen |

Die Konten **Trainer Edit** (Trainer/in, Kursersteller/in), **Trainer View**
(Trainer/in ohne Bearbeitungsrecht), **Student Eins** und **Student Zwei** sind
im Pilotkurs eingeschrieben.

## Noch nicht nachgewiesen

Für die Anmeldung als **Trainer View** und als Schülerkonto liegen in diesem
Checkout keine Zugangsdaten oder eine zulässige Identitätswechsel-Funktion vor.
Deshalb sind der direkte Setzen-/Zurücknehmen-Test der zweiten Lehrkraftrolle
und die Schüleransicht (Sichtbarkeit, eigener Status, keine fremden Status) noch
offen. Issue #10 darf erst nach diesen beiden UI-Tests geschlossen werden.
