# Moodle-Plugins für Abhaklisten und Webservices

Stand: 18. Juli 2026. Untersucht wurden ausschließlich Erweiterungen, die im [offiziellen Moodle-Plugin-Verzeichnis](https://moodle.org/plugins/) gelistet sind. Kompatibilität bedeutet hier: Der jeweilige Verzeichniseintrag nennt Moodle 5.0 und/oder 5.1. Die technischen Aussagen wurden gegen den jeweiligen Quellcode geprüft.

## Ergebnis in einem Satz

Für einen iPhone-Kurzbefehl, der Lehrkräfte mehrere Schüler abhaken lässt, ist **Attendance** (`mod_attendance`) der einzige ernsthafte Fund: Es kann seine Aktivität und einen Vorgang (dort: Sitzung) per Webservice anlegen und den Status eines *anderen* Schülers setzen. Es gibt aber **bei keinem der untersuchten Kandidaten einen Lehrkraft-Bulk-Endpunkt**; ein Kurzbefehl müsste für jede ausgewählte Person einen einzelnen Statusaufruf ausführen. Fachlich ist Attendance allerdings eine Umwidmung einer Anwesenheitsverwaltung.

## Anforderungen als Prüfraster

Ein Kandidat ist nur dann besonders passend, wenn er zugleich

- einen Vorgang für einen Kurs anlegen kann,
- Lehrkräften die Mehrfachpflege für eingeschriebene Schüler erlaubt,
- Schülern nur den eigenen offenen/erledigten Stand zeigt,
- auf iPhone bzw. über REST gut bedienbar ist und
- keine externe Schülerdatenhaltung einführt.

## Kandidaten

### 1. Attendance (`mod_attendance`) — stärkster API-Kandidat, aber fachlicher Workaround

**Was es ist.** Die Aktivität ist im [Plugin-Verzeichnis](https://moodle.org/plugins/mod_attendance) gelistet. Ihre Lehrkraftansicht zeigt die Kursteilnehmer mit konfigurierbaren Status und Kommentaren; Sitzungen können auch für Gruppen angelegt werden. Der [Release 2025111100](https://moodle.org/plugins/mod_attendance/2025111100/38665) nennt Moodle 5.0 und 5.1. Das normale Modell wäre: eine Attendance-Aktivität je Kurs, ein Abhakvorgang als Sitzung und ein reduzierter Statussatz, etwa „erledigt“ / „offen“.

**API und Rechte.** Der vom Plugin registrierte, aktivierte Service enthält `mod_attendance_add_attendance`, `mod_attendance_add_session`, `mod_attendance_get_session`, `mod_attendance_get_sessions` und `mod_attendance_update_user_status` ([`db/services.php`](https://github.com/danmarsden/moodle-mod_attendance/blob/MOODLE_500_STABLE/db/services.php)). Der Quellcode verlangt für das Anlegen der Aktivität `mod/attendance:addinstance`, für eine Sitzung `mod/attendance:manageattendances`; `update_user_status` nimmt `sessionid`, `studentid`, `takenbyid`, `statusid` und `statusset`. Mit `mod/attendance:takeattendances` darf die Lehrkraft damit einen anderen Schüler setzen; ohne dieses Recht ist ausschließlich Selbstmarkierung zulässig ([`externallib.php`](https://github.com/danmarsden/moodle-mod_attendance/blob/MOODLE_500_STABLE/externallib.php)).

Es gibt **keine Bulk-Funktion**: Für 15 ausgewählte Schüler wären 15 `update_user_status`-Aufrufe nötig. Der Aufruf protokolliert aber den Schüler, Status, Zeitpunkt und `takenby`; die Privacy-Implementierung weist zudem `ipaddress` und Bemerkungen als gespeicherte Daten aus ([`classes/privacy/provider.php`](https://github.com/danmarsden/moodle-mod_attendance/blob/MOODLE_500_STABLE/classes/privacy/provider.php)).

**iPhone und Transparenz.** Das Plugin registriert ausdrücklich einen Moodle-App-Handler für die Aktivitätsansicht ([`db/mobile.php`](https://github.com/danmarsden/moodle-mod_attendance/blob/MOODLE_500_STABLE/db/mobile.php)); daneben funktioniert die registrierte REST-API für einen Kurzbefehl. Schüler können ihre eigenen Sitzungen/Status in der Aktivität sehen. Vor einem Einsatz muss getestet werden, ob die gewählte Statuskonfiguration Schülern wirklich nur die beabsichtigte Sicht gibt.

**Datenschutz und Betrieb.** Es bleibt vollständig auf dem Moodle-Server; es wird kein SaaS-Konto benötigt. Allerdings entstehen detaillierte Status-, Zeit-, Lehrkraft- und IP-Logs. Die schulische Rechtsgrundlage, Aufbewahrungsfrist und die Beschränkung des Tokens auf genau diesen Service/Kurs sind deshalb vor dem Pilot verbindlich zu klären.

**Passung.** Sehr gut für „schnell für viele markieren, später auswerten, iPhone-Kurzbefehl“; mittel für die verständliche Darstellung eines Elternbriefs oder anderer Gegenstände, weil die Oberfläche und Begriffe „Anwesenheit“ und „Sitzung“ verwendet.

### 2. Checklist (`mod_checklist`) — beste Listenoberfläche, keine Lehrkraft-API

**Was es ist.** [Checklist](https://moodle.org/plugins/mod_checklist) ist eine Aktivität für Lehrkraft- oder Schüler-Checklisten: verschachtelte und optionale Punkte, Fortschrittsbalken, private Schülerpunkte, Lehrerkommentare und eine Lehrkraftansicht zum Fortschritt. Der aktuelle Quellcode unterstützt Moodle 5.0/5.1 (und darüber hinaus) ([`version.php`](https://github.com/davosmith/moodle-checklist/blob/master/version.php)); die passende Mobilintegration ist als Moodle-App-Handler registriert ([`db/mobile.php`](https://github.com/davosmith/moodle-checklist/blob/master/db/mobile.php)).

**API-Grenze.** Es existieren nur zwei registrierte externe Funktionen: `mod_checklist_update_student_comment` und `mod_checklist_update_item_state` ([`db/services.php`](https://github.com/davosmith/moodle-checklist/blob/master/db/services.php)). Die Statusfunktion fordert `mod/checklist:updateown` und setzt das Ziel hart auf den eingeloggten `$USER->id`; sie kann also nur den eigenen Punkt ändern, nicht den eines Schülers durch eine Lehrkraft ([`update_item_state.php`](https://github.com/davosmith/moodle-checklist/blob/master/classes/external/update_item_state.php)). Weder eine belegte Anlage-API noch ein Lehrkraft-Override oder Bulk-Aufruf ist vorhanden.

**Datenschutz und Betrieb.** Kein externer Dienst. Das Plugin speichert neben Check-Status und Zeiten auch Lehrkraft-ID/-zeit sowie Kommentare; diese Felder sind in seiner Privacy-API beschrieben ([`classes/privacy/provider.php`](https://github.com/davosmith/moodle-checklist/blob/master/classes/privacy/provider.php)).

**Passung.** Die verständlichste Moodle-UI für die fachliche Aufgabe und Schülertransparenz. Sie fällt für den gewünschten Lehrkraft-Kurzbefehl aber aus, solange kein eigenes Erweiterungsplugin geschrieben oder das Plugin selbst erweitert wird.

### 3. Completion Progress (`block_completion_progress`) — transparente Übersicht, kein Vorgangssystem

**Was es ist.** [Completion Progress](https://moodle.org/plugins/block_completion_progress) visualisiert die vorhandenen Moodle-Aktivitätsabschlüsse farbcodiert und bietet eine Lehrkraftübersicht. Der [5.0/5.1-kompatible Release](https://moodle.org/plugins/block_completion_progress/versions) ist im Verzeichnis ausgewiesen. Es erzeugt keine Aktivität; es zeigt nur deren vorhandenen Abschluss an.

**API und iPhone.** Die einzige registrierte Funktion liest Daten zur Fortschrittsanzeige (`block_completion_progress_get_blockinstance_data`); sie schreibt keine Abschlüsse ([`db/services.php`](https://github.com/jonof/moodle-block_completion_progress/blob/master/db/services.php)). Damit ergänzt es einen Moodle-Kern-Ansatz, ersetzt aber weder das Anlegen von Vorgängen noch die iPhone-Pflege. Die Browseransicht ist auf iPhone nutzbar; eine eigene Moodle-App-Integration ist im Quellbaum nicht ausgewiesen.

**Datenschutz und Betrieb.** Kein externer Dienst. Der Block speichert pro Benutzer einen Prozentsatz und Änderungszeitpunkt, was seine Privacy-API offenlegt ([`classes/privacy/provider.php`](https://github.com/jonof/moodle-block_completion_progress/blob/master/classes/privacy/provider.php)).

**Passung.** Gute optionale Schüler- und Lehrkraftübersicht, falls Aktivitätsabschluss oder Attendance die Datenquelle wird; keine Abhaklösung an sich.

### 4. Checklist-Block (`block_checklist`) — kleine Ergänzung zu Checklist, keine API-Lösung

Der [Checklist-Block](https://moodle.org/plugins/block_checklist/4.0.0.1/38289) ist für Moodle 5.0/5.1 gelistet und zeigt Fortschrittsbalken für eine Checklist-Aktivität. Er braucht `mod_checklist` und fügt keine Schreib- oder Lehrkraft-Webservices hinzu. Deshalb verbessert er allenfalls die Übersicht, löst aber den Kernengpass nicht.

### 5. Sync Webservice (`local_sync_service`) — API-Erweiterung, aber zu alt und am Bedarf vorbei

Der im [Plugin-Verzeichnis gelistete Sync Webservice](https://moodle.org/plugins/local_sync_service) erweitert Moodle tatsächlich um Webservices zum Anlegen von URL-, Datei-, Ordner-Modulen und Kursabschnitten ([`db/services.php`](https://github.com/MoodleSync/sync-plugin/blob/main/db/services.php)). Er bietet *keine* allgemeine Aktivitätsanlage, keine Abschlussüberschreibung und keine Schülerstatus-API. Der Maintainer dokumentiert Tests nur bis Moodle 4.2 ([README](https://github.com/MoodleSync/sync-plugin)); der aktuelle Quellcode setzt mindestens Moodle 3.11 voraus, belegt aber nicht 5.0/5.1 ([`version.php`](https://github.com/MoodleSync/sync-plugin/blob/main/version.php)).

**Passung.** Für dieses Vorhaben ausschließen: nicht als kompatibel belegt, erweitert die falschen Modultypen und würde trotzdem keine Abhaklogik liefern.

## Rangfolge für einen späteren Pilot

1. **Attendance** — nur dann pilotieren, wenn die Fachbegriffe und die Darstellung einer „Sitzung“ als Abhakvorgang akzeptabel sind. Es ist der einzige Kandidat mit kompletter Lehrkraft-Status-API und Modul-/Vorgangsanlage.
2. **Checklist mit optionalem Checklist-Block** — pilotieren, wenn die besonders klare Listen- und Schüleroberfläche wichtiger ist als der Kurzbefehl; Statuspflege bliebe im Moodle-UI.
3. **Completion Progress** — als Darstellungsergänzung zu einem Kern-Abschluss- oder Attendance-Pilot, nicht allein.

**Ausgeschlossen:** Sync Webservice (Kompatibilität nicht belegt und keine Statuslogik). Andere Drittanbieter-Erweiterungen wurden nicht empfohlen, weil für die konkrete Kombination aus Aktivität, Lehrkraft-Statuspflege, Schüleransicht und 5.0/5.1-API keine gleich starke, offiziell gelistete Option belegt werden konnte.

## Praktische Testfragen vor einer Entscheidung

1. Lässt euer Moodle-Administrator den integrierten Service `mod_attendance` für ein auf Lehrkräfte beschränktes Token zu?
2. Können in einer Test-Attendance die Statusbezeichnungen und Schüleransicht so konfiguriert werden, dass „erledigt/offen“ verständlich und ohne Anwesenheitsmissverständnis erscheint?
3. Liefert `mod_attendance_update_user_status` im Test den erwarteten Audit-Eintrag für beide Trainerinnen und zeigt der Bericht genau die gesuchten offenen Schüler?
4. Falls Checklist bevorzugt wird: Ist die Moodle-UI auf dem iPhone schnell genug, wenn mehrere Schüler nacheinander markiert werden?
