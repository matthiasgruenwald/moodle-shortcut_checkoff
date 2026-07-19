# Stundenraster als verborgene Moodle-Gruppen

Stand: 19. Juli 2026. Das Stundenraster liegt pro Kurs in neun speziellen
Moodle-Gruppen. Diese Lösung benötigt kein neues Moodle-Plugin und kein
anlegbares Kursmodul.

## Datenmodell

Jede Stunde ist eine leere Gruppe:

| Technische Kennung (`idnumber`) | Sichtbarer Gruppenname |
| --- | --- |
| `stundenraster:01` | `zz Stundenraster · 01. Stunde = HH:MM` |
| … | … |
| `stundenraster:09` | `zz Stundenraster · 09. Stunde = HH:MM` |

Die Lehrkraft ersetzt ausschließlich `HH:MM` durch die Beginnzeit. Der
Kurzbefehl findet Gruppen über die `idnumber`, sortiert sie nach dem zweistelligen
Stundenteil und liest die Uhrzeit aus dem Namen. Er akzeptiert nur
`^zz Stundenraster · ([0-9]{2})\\. Stunde = ([01][0-9]|2[0-3]):[0-5][0-9]$`.
Fehlt eine Gruppe oder enthält sie keine valide Uhrzeit, meldet er die betroffene
Stunde statt eine Zeit zu schätzen.

## Sichtbarkeit

Die Gruppen werden mit `visibility=1` (nur Gruppenmitglieder) und
`participation=false` angelegt. Sie haben keine Mitglieder. Damit sind sie für
Schüler nicht sichtbar und nehmen nicht an Gruppenaktivitäten teil; Lehrkräfte
mit den nötigen Kursrechten können sie weiterhin verwalten und der Lehrkraft-Token
kann sie lesen.

Die Namen beginnen mit `zz`, weil Datenbank-Kollationen Sonderzeichen
unterschiedlich einsortieren können. So stehen sie in der normalen
Gruppensortierung hinter üblichen Klassengruppen, bleiben aber für Lehrkräfte
verständlich.

## API-Ablauf

* Einmalig anlegen: `core_group_create_groups` mit Kurs-ID, Name, `idnumber`,
  `visibility=1` und `participation=false`.
* Lesen: `core_group_get_course_groups(courseid)`; nur `idnumber` mit Präfix
  `stundenraster:` auswerten.
* Eine Gruppierung „Stundenraster“ wäre nur zusätzliche UI-Ordnung. Sie ist
  nicht nötig und würde weitere Webservice-Funktionen erfordern.

Im Pilotkurs wurden alle neun Gruppen mit diesem Schema erfolgreich angelegt und
über `core_group_get_course_groups` wiedergefunden.

## Quellen

* [Moodle 5.0: Parameter von `core_group_create_groups`](https://github.com/moodle/moodle/blob/MOODLE_500_STABLE/group/externallib.php#L68-L100)
* [Moodle 5.0: Rückgabe von `core_group_get_course_groups`](https://github.com/moodle/moodle/blob/MOODLE_500_STABLE/group/externallib.php#L333-L353)
* [Moodle 5.0: Sichtbarkeitslogik](https://github.com/moodle/moodle/blob/MOODLE_500_STABLE/group/classes/visibility.php)
