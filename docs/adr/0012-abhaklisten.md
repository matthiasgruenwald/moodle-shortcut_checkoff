# ADR 0012: Abhaklisten

## Entscheidung

Issue #12 wird als Apple-Kurzbefehl „Abhaklisten“ umgesetzt. Die XML-Datei
`shortcuts/Abhaklisten.xml` verwendet dieselbe REST-Grundstruktur
wie die vorhandene Schnellerfassung: `server.php`, `wstoken`,
`moodlewsrestformat=json`, `Detect Dictionary` und danach
`Get Dictionary Value`.

## Ablauf und API

1. `mod_assign_get_assignments` lädt die Vorgänge des festgelegten Kurses.
2. `core_enrol_get_enrolled_users` liefert die vollständige Teilnehmerliste.
   Es gibt bewusst keinen Teilgruppenfilter (Abgrenzung zu Issue #11).
3. Lehrkräfte wählen einen oder mehrere Vorgänge und danach einen oder mehrere
   Schüler. Erst nach einer ausdrücklichen Bestätigung verarbeitet der
   Kurzbefehl jede Vorgang-Schüler-Kombination.
4. Für jede Kombination ruft der Kurzbefehl zuerst
   `core_completion_get_activities_completion_status` auf und danach
   `core_completion_override_activity_completion_status` mit `newstate=1`.
   Moodle bleibt damit die Quelle und das Abhakprotokoll.

## Konfiguration

Die drei nicht geheimen Text-Aktionen am Anfang sind sichtbar: Moodle-Basis-URL,
Kurs-ID und Debugmodus. In die Basis-URL kommt nur der Host, etwa
`meinmoodle.de`; `https://` und der Pfad `/webservice/rest/server.php` werden
später intern ergänzt. Der persönliche Token wird beim ersten Start über Moodles
Schlüssel-Seite abgefragt und als `.env.abhaklisten.txt` gespeichert; er steht nie
in der teilbaren Vorlage. Der Debugmodus ist zentral (`1` zeigt die
Override-Rohantwort, `0` unterdrückt sie).

## Fehlerbehandlung

Fehlt die Token-Datei, führt der Kurzbefehl durch die persönliche Einrichtung.
Nicht als Dictionary erkennbare Antworten führen zu einer leeren Auswahl und
werden dadurch nicht als gültige Moodle-Daten weiterverarbeitet. Moodle-
`errorcode`-Antworten des Vorgangsaufrufs werden explizit abgefangen und mit
Fehlercode angezeigt. Ein Fehler im Netzwerk oder in einem späteren Aufruf kann
bereits vorher gesetzte Personen nicht zurückrollen; der Alert beschreibt daher
den Lauf als potenziell teilweise durchgeführt.

## Bewusste Vereinfachungen

Es gibt keinen kursübergreifenden Kurswähler, keinen Schülergruppenfilter und
keinen neuen Moodle-Endpunkt. Das verworfene Stundenraster ist bewusst nicht
Bestandteil dieses Kurzbefehls. Für die Auswahllisten werden aus den Moodle-
Wörterbüchern lesbare Texte aus Name und interner ID erzeugt; die ID dient nur
intern zum folgenden Webservice-Aufruf.

## Prüfung

Die XML-Datei wird mit `scripts/validate_shortcut.py` geprüft, anschließend mit
`scripts/sign_shortcut.sh` archiviert und signiert. Die offizielle Moodle-
External-Services-Dokumentation beschreibt die Live-API-Dokumentation als
maßgebliche Quelle; die aktivierten Funktionen und Rechte sind zusätzlich in
`docs/agents/moodle-webservices.md` festgehalten.
