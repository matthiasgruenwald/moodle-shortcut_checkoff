# Moodle-Webservice-Rechte

Stand: 19. Juli 2026. Diese Datei ist die projektweite Referenz für den
konfigurierten Moodle-Testdienst. Sie enthält **nur Funktionsnamen und Zwecke**;
Moodle-URL und Token liegen ausschließlich in der ignorierten Datei
`.env.testmoodle`.

## Aktiviert und praktisch geprüft

| Funktion | Zweck im Abhaklisten-System |
| --- | --- |
| `core_course_get_contents` | Kursabschnitte und Kursmodule einschließlich Sichtbarkeit lesen. |
| `core_enrol_get_enrolled_users` | Eingeschriebene Schüler eines Kurses laden. |
| `mod_assign_get_assignments` | Aufgabeninformationen für die Vorgangsauswahl lesen. |
| `core_courseformat_get_state` | Kurseditor-Zustand lesen, etwa Modul- und delegierte Abschnitts-IDs. |
| `core_courseformat_update_course` | Bestehende Module zeigen, verbergen, direkt in einen Zielabschnitt duplizieren oder verschieben. Sichtbarkeitsänderungen anschließend mit `core_courseformat_get_state` prüfen. |
| `core_update_inplace_editable` | Eine kopierte Vorlagenaktivität über `core_course` / `activityname` umbenennen. Dadurch bleibt die Aufgaben-Vorlage mit trainerseitigem Abschluss unverändert erhalten; nur der sichtbare Vorgangsname wird gesetzt. |
| `core_courseformat_new_module` | Nur Unterabschnitte (`subsection`) anlegen. Für neue Vorgänge oder das Stundenraster nicht verwenden. |
| `core_completion_get_activities_completion_status` | Abschlussstatus eines Schülers im Kurs lesen. |
| `core_completion_override_activity_completion_status` | Abschluss eines Schülers als Lehrkraft setzen und protokollieren. |
| `core_group_create_groups` | Kursgruppen anlegen, unter anderem die Gruppen des Stundenrasters. |
| `core_group_update_groups` | Gruppennamen und Konfiguration des Stundenrasters aktualisieren. |
| `core_group_add_group_members` | Schüler zu einer Gruppe hinzufügen. |
| `core_group_get_course_groups` | Gruppen lesen; Quelle für das Stundenraster. |
| `core_group_get_group_members` | Mitglieder einer Gruppe lesen. |

## Stundenraster

Das Stundenraster besteht aus neun leeren Kursgruppen mit `idnumber`
`stundenraster:01` bis `stundenraster:09`. Sie sind mit `visibility=1`,
`participation=false` und ohne Mitglieder angelegt. Der aktuelle Name enthält
die Uhrzeit, etwa `zz Stundenraster · 01. Stunde = 08:15`.

Details und Parservertrag: [`../research/moodle-stundenraster-gruppen.md`](../research/moodle-stundenraster-gruppen.md).

## Nicht aktiviert bzw. nicht verwenden

| Funktion / Weg | Grund |
| --- | --- |
| `mod_page_get_pages_by_courses` | Derzeit nicht im Dienst; wird für die Gruppenlösung nicht benötigt. |
| `core_group_create_groupings`, `core_group_assign_grouping`, `core_group_get_course_groupings` | Nicht aktiviert. Eine Gruppierung wäre nur zusätzliche UI-Ordnung und für das Stundenraster nicht erforderlich. |
| `core_courseformat_new_module` für Page, Aufgabe, Datei, URL oder Text-/Medienbereich | Moodle-Core erlaubt hier nur `subsection`. Siehe [`../research/moodle-5-quickcreate-module-types.md`](../research/moodle-5-quickcreate-module-types.md). |
| Fälligkeitsdatum einer Aufgabe per bestehendem Dienst setzen | Kein hierfür aktivierter Schreib-Endpunkt. Für den ersten Pilot bleibt das Datum optional; eine spätere Erweiterung braucht einen konkret belegten, eng berechtigten Schreibweg. |

## Berechtigungsprinzip

Neue Funktionen nur dann in den Moodle-Dienst aufnehmen, wenn ein konkreter
Kurzbefehlsschritt sie benötigt. Nach jeder Änderung Token erneuern, den
Minimalaufruf testen und diese Datei aktualisieren. Tokens nie ausgeben,
einchecken oder in GitHub-Issues schreiben.
