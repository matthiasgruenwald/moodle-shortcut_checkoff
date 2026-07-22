# Moodle-Webservice-Rechte

Stand: 22. Juli 2026. Diese Datei ist die projektweite Referenz für den
Moodle-Dienst **„Abhakliste“**. Er darf ausschließlich die sieben Funktionen
der folgenden Tabelle enthalten. Moodle-URL und Token liegen ausschließlich in
der ignorierten Datei `.env.testmoodle`. Die reduzierte Konfiguration und der
aktuelle Kurzbefehl sind erfolgreich getestet.

## Im Dienst zu belassen

| Funktion | Direkter Einsatz im aktuellen Kurzbefehl |
| --- | --- |
| `core_course_get_contents` | Kursabschnitte und Kursmodule einschließlich Sichtbarkeit lesen. |
| `core_enrol_get_enrolled_users` | Eingeschriebene Schüler eines Kurses laden. |
| `core_courseformat_get_state` | Kurseditor-Zustand lesen, etwa Modul- und delegierte Abschnitts-IDs. |
| `core_courseformat_update_course` | Die versteckte Aufgaben-Vorlage in den Zielabschnitt kopieren und die Kopie sichtbar machen. |
| `core_update_inplace_editable` | Eine kopierte Vorlagenaktivität über `core_course` / `activityname` umbenennen. Dadurch bleibt die Aufgaben-Vorlage mit trainerseitigem Abschluss unverändert erhalten; nur der sichtbare Vorgangsname wird gesetzt. |
| `core_completion_get_activities_completion_status` | Abschlussstatus eines Schülers im Kurs lesen. |
| `core_completion_override_activity_completion_status` | Abschluss eines Schülers als Lehrkraft setzen und protokollieren. |

## Nicht aktiviert bzw. nicht verwenden

| Funktion / Weg | Grund |
| --- | --- |
| `core_course_update_courses` | Kann unter anderem Kurs- und Terminwerte ändern; der Kurzbefehl ruft sie nicht auf. |
| `core_courseformat_new_module` | Der Kurzbefehl legt keine Unterabschnitte an; neue Vorgänge entstehen durch Kopieren der Aufgaben-Vorlage. |
| `core_enrol_get_enrolled_users_with_capability`, `core_enrol_get_users_courses` | Der Kurzbefehl braucht weder eine rollenbasierte Teilnehmerliste noch eine Kursliste eines Nutzers. |
| Alle `core_group_*`-Funktionen | Gruppen und Stundenraster sind nicht Bestandteil der aktuellen Kurzbefehlsversion. |
| `mod_assign_get_assignments` | Die Vorgangsauswahl beruht auf `core_course_get_contents`; dieser Endpunkt wird nicht aufgerufen. |
| `mod_page_get_pages_by_courses` | Pages werden nicht ausgelesen. |
| Fälligkeitsdatum einer Aufgabe per bestehendem Dienst setzen | Der Kurzbefehl setzt keine Fälligkeitsdaten. Eine spätere Erweiterung braucht einen konkret belegten, eng berechtigten Schreibweg. |

## Berechtigungsprinzip

Neue Funktionen nur dann in den Moodle-Dienst aufnehmen, wenn ein konkreter
Kurzbefehlsschritt sie benötigt. Nach jeder Änderung Token erneuern, den
Minimalaufruf testen und diese Datei aktualisieren. Tokens nie ausgeben,
einchecken oder in GitHub-Issues schreiben.
