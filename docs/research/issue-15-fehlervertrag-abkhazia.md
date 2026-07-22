# Fehlervertrag für den Abhaklisten-Kurzbefehl

Stand: 21. Juli 2026. Diese Notiz beantwortet die Recherchefrage aus
„Fehlerfälle und Rückmeldungen auf alle Abhaklisten-Aufrufe übertragen“.
Sie verwendet ausschließlich Funktionsnamen; Moodle-Adresse und Tokens bleiben
außerhalb dieses Dokuments.

## Entscheidungsgrundsatz

Jeder Netzaufruf endet genau in einem von drei Zuständen:

1. **keine verwertbare Antwort**: Der Kurzbefehl kann nicht entscheiden, ob
   das iPhone offline ist oder Moodle nicht erreichbar ist. Er stoppt den
   aktuellen Ablauf mit „Moodle ist nicht erreichbar. Verbindung prüfen und
   die gesamte Auswahl erneut schreiben.“ Einzelne Schreibvorgänge werden
   dabei nicht rekonstruiert. Die konkrete Apple-Netzprobe wird getrennt
   entschieden.
2. **Moodle-Fehlerobjekt**: Eine REST-JSON-Fehlerantwort enthält mindestens
   `exception` oder `errorcode`; `message` ist nur technische Ergänzung. Der
   Kurzbefehl zeigt keine Rohantwort und stoppt den aktuellen Ablauf.
3. **fachlich vollständige Erfolgsantwort**: Erst nach Prüfung der jeweils
   erwarteten Schlüssel bzw. des erwarteten Zustands darf die Antwort in Listen
   übernommen oder ein Folgeschritt ausgeführt werden.

Damit ersetzt ein einzelner Test auf Textfragmente nicht die Fehlerbehandlung:
eine nicht als Dictionary lesbare Antwort, ein Fehlerobjekt und eine formal
gültige, aber unvollständige Antwort bleiben drei verschiedene Fehlerfälle.

## Nutzertexte und Maßnahmen

| Klasse | Meldung für Lehrkräfte | Aktion |
| --- | --- | --- |
| Kein Netz / Moodle nicht erreichbar | „Moodle ist nicht erreichbar. Verbindung prüfen und die gesamte Auswahl erneut schreiben.“ | Lauf beenden. Nach einer zuverlässigen Verbindung, etwa mobilen Daten, wird die vollständige Auswahl erneut geschrieben. |
| Token ungültig, abgelaufen oder entzogen | „Moodle-Zugang ist nicht gültig. Persönlichen Schlüssel neu einrichten.“ | Nur die lokale Token-Datei ersetzen lassen; keinen Schlüssel anzeigen. |
| Dienst oder Berechtigung fehlt | „Dieser Moodle-Zugang darf diesen Schritt nicht ausführen. Moodle-Administration kontaktieren.“ | Lauf beenden; Funktion und technische Details höchstens im lokalen Debugmodus. |
| Kurs, Schüler oder Vorgang nicht mehr vorhanden / nicht mehr zugänglich | „Die Auswahl ist nicht mehr aktuell. Liste neu laden und erneut auswählen.“ | Lauf beenden und zur erneuten Auswahl zurückkehren. |
| Anfrage oder erwartete Antwort ungültig | „Moodle lieferte keine verwendbaren Daten. Bitte erneut versuchen; falls der Fehler bleibt, Moodle-Administration kontaktieren.“ | Lauf beenden; keine unvollständige Liste nutzen. |
| Schreibantwort fehlt oder ist unklar | „Moodle ist nicht erreichbar. Verbindung prüfen und die gesamte Auswahl erneut schreiben.“ | Keine Einzelstatusklärung und keine Fortsetzung im selben Lauf; nach Netzwechsel vollständige Auswahl neu schreiben. |

Die Apple-Netzprobe kann später die erste Klasse feiner aufteilen. Bis sie im
Schulnetz nachgewiesen ist, wird ausdrücklich nicht „kein Internet“ behauptet.

## Zuordnung zu den tatsächlich genutzten Moodle-Funktionen

| Funktion | Zweck | Erfolgsvertrag | Fehlervertrag |
| --- | --- | --- | --- |
| `core_course_get_contents` | sichtbare Vorgänge laden, nach einer Kopie erneut laden | Liste von Kursabschnitten; vor Listenaufbau lesbar | Lesefehler: aktuelle Auswahl nicht verwenden, Lauf beenden. Nach Kopie: neuen Vorgang nicht weiter verarbeiten. |
| `core_enrol_get_enrolled_users` | Schüler laden | lesbare Nutzerliste; nur Rollen `student` übernehmen | Lesefehler: keine Schülerauswahl zeigen, Lauf beenden. |
| `core_completion_get_activities_completion_status` | Abschlussstatus vor einer Auswahl lesen | `statuses` ist vorhanden und der Ziel-`cmid` ist auffindbar | Lesefehler: Lauf beenden; nach zuverlässiger Verbindung gesamte Auswahl erneut starten. |
| `core_completion_override_activity_completion_status` | Abschluss auf erledigt bzw. offen setzen | Rückgabe bestätigt Ziel-Schüler, Ziel-`cmid` und gewünschten Status | Bei fehlender/unklarer Antwort Lauf beenden. Keine Einzelstatusklärung; nach Netzwechsel vollständige Auswahl neu schreiben. |
| `core_courseformat_get_state` | Zielabschnitt für neuen Vorgang bestimmen | genau ein hervorgehobener, verwendbarer Abschnitt | Kein Zielabschnitt: „Kein Zielabschnitt gefunden. Vorgang im Moodle-Kurs anlegen.“ Lauf beenden. |
| `core_courseformat_update_course` mit `cm_duplicate` | Vorlage kopieren | Kopie ist anschließend im neu gelesenen Kursinhalt identifizierbar | Schreibfehler oder keine auffindbare Kopie: nicht umbenennen oder sichtbar schalten; „Vorgang möglicherweise angelegt. Moodle-Kurs prüfen.“ |
| `core_update_inplace_editable` | Kopie umbenennen | neue Bezeichnung nach erneutem Kursinhalt-Lesen sichtbar | Bei unklarer Antwort Kursinhalt lesen und Namen prüfen; kein zweites Umbenennen. |
| `core_courseformat_update_course` mit `cm_show` | neuen Vorgang sichtbar schalten | erneuter Kursinhalt meldet die Kopie sichtbar | Die bekannte Rückgabe kann trotz wirksamer Änderung eine Warnung enthalten; daher Sichtbarkeit lesen statt Rohantwort bewerten. Bei unklarer Lage Moodle-Kurs prüfen, nicht erneut schreiben. |

`mod_assign_get_assignments`, `core_group_get_course_groups` und die übrigen
freigeschalteten Dienste gehören nicht zum aktuellen Shortcut-Ablauf. Sie
übernehmen bei einer späteren Verwendung denselben Lesevertrag.

## Umsetzungskonsequenzen

- Die vorhandene Prüfung auf `exception`/`errorcode` wird vor **jeden**
  Lese- und Schreib-Folgezugriff gezogen, nicht nur vor `Kursinhalt` und
  `Schüler`.
- Fehlertexte zeigen weder Rohantwort noch Token, Moodle-Adresse, Schüler-ID
  oder Kurs-ID. Der Debugmodus darf technische Antwortdaten nur lokal und
  bewusst aktiviert zeigen.
- Nach einem Verbindungsabbruch wird keine lokale Teil-Zusammenfassung
  angezeigt. Die Auswahl wird erst mit einer zuverlässigen Verbindung erneut
  vollständig geschrieben.
- Die Erneut-Ausführung ist bewusst der einfachere Wiederanlauf statt einer
  komplexen Einzelstatusklärung. Eine belastbare Verbindung (bei instabilem
  WLAN etwa mobile Daten) ist dafür Voraussetzung.

## Quellen

- Die vorhandene Shortcut-Quelle verwendet REST-JSON und prüft bislang nur
  den anfänglichen Kursinhalt und die Schülerliste:
  `shortcuts/build_abhaklisten_shortcut.py`.
- Moodle beschreibt REST-JSON-Fehler als Exception-Objekte mit u. a.
  `exception`, `errorcode` und `message`:
  [Errors handling in web services](https://docs.moodle.org/dev/Errors_handling_in_web_services).
- Der bekannte `cm_show`-Sonderfall und die notwendige Leseverifikation sind
  im lokalen Pilotbefund
  `docs/research/moodle-5-quickcreate-module-types.md` dokumentiert.
