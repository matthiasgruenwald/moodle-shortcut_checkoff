# Moodle-Local-Plugins: API-Erweiterungen für Aufgaben

Stand: 19. Juli 2026. Untersucht wurden ausschließlich Einträge des
[offiziellen Moodle-Plugin-Verzeichnisses](https://moodle.org/local/plugins/)
und der dort verlinkte Quellcode, insbesondere `db/services.php`,
External-Function-Parameter und `version.php`. „Aufgabe“ bedeutet im Folgenden
`mod_assign`, nicht Quiz oder Schülerabgabe.

## Ergebnis

**Kein geprüfter Verzeichnis-Kandidat stellt eine belegte External Function
bereit, die eine `mod_assign`-Instanz anlegt, umbenennt, ihr globales
Fälligkeitsdatum setzt oder ihre Abschlusskonfiguration ändert.** Der einzige
teilweise einschlägige Kandidat ist *Sync Webservice*: Er kann vorhandene
Kursmodule an eine Position verschieben, aber seine drei Erzeugungs-Endpunkte
sind im Quellcode fest auf URL, Ressource und Ordner festgelegt.
[Plugin-Eintrag](https://moodle.org/plugins/local_sync_service),
[Service-Registrierung](https://github.com/MoodleSync/sync-plugin/blob/v3.0.5/db/services.php),
[Parameter/Implementierungen](https://github.com/MoodleSync/sync-plugin/blob/v3.0.5/externallib.php)

Empfehlung: Kein Drittanbieter-Plugin hierfür installieren. Für einen wirklich
benötigten Schreibweg ein kleines eigenes `local_…`-Plugin mit einer engen
External Function für genau `name`, `duedate` und explizit ausgewählte
Abschlussfelder bauen. Es soll den regulären Moodle-Modul-Updatepfad kapseln,
Kontext und `moodle/course:manageactivities` prüfen und keine Tabellen direkt
schreiben. Moodle beschreibt die dafür erforderlichen Parameter-, Rückgabe-,
Kontext- und Capability-Prüfungen in der
[5.2-External-Service-Anleitung](https://moodledev.io/docs/5.2/apis/subsystems/external/writing-a-service).

## Kandidatenübersicht

Legende: ✓ = belegt, △ = nur enger, andersartiger Teilaspekt, — = nicht
belegt/ausgeschlossen. „5.2“ bedeutet eine ausdrückliche Angabe oder eine
eindeutige Gegenangabe, **nicht** bloß eine aus `requires` abgeleitete
Funktionsgarantie.

| Local Plugin | 1 Name | 2 globale Fälligkeit | 3 Abschlussregel | 4 `assign` anlegen | 5 vorhandene Aktivität aktualisieren | 5.2-Kompatibilität | Risiko / Urteil |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [Sync Webservice](https://moodle.org/plugins/local_sync_service) (`local_sync_service`) | — | — | — | — | △ nur Position eines Kursmoduls | **klar nicht ausgewiesen**: Verzeichnis testet nur bis 4.2.2 | Nicht einsetzen: breiter, standardmäßig aktivierter Dienst mit Dateiupload/-download und nicht eingeschränkten Benutzern; zusätzlich ist `core_course_delete_modules` im mitgelieferten Dienst enthalten. |
| [QBank Remote Manager](https://moodle.org/plugins/local_qbankremotemanager) (`local_qbankremotemanager`) | — | — | — | — | △ erstellt ausschließlich ein **Quiz** | behauptet „Moodle 4.1 or newer“, also 5.2 eingeschlossen, aber ohne eigene 5.2-Testangabe | Kein Aufgabenkandidat; großer Rechteumfang für Fragenbank und Quiz, plus XML-Import/Draft-Dateien. |
| [Api Query](https://moodle.org/plugins/local_apiquery) (`local_apiquery`) | — | — | — | — | — | keine ausdrückliche 5.2-Angabe; Quellcode nennt 4.1+ | Ausschließen: nur freigegebene Leseabfragen; ein generischer SQL-Endpunkt wäre selbst bei DML ein falscher, integritätsgefährdender Updateweg. |
| [Webservice manage sections](https://moodle.org/plugins/local_wsmanagesections) (`local_wsmanagesections`) | — | — | — | — | —; aktualisiert **Kursabschnitte**, keine Aktivitäten | **klar nicht ausgewiesen**: Release 2023, `requires` Moodle 3.3 | Falschobjekt und alte API-Oberfläche; nicht als Modul-Updateadapter verwenden. |
| [eLeDia Webservicesuite](https://moodle.org/plugins/local_eledia_webservicesuite) (`local_eledia_webservicesuite`) | — | — | — | — | —; Nutzer, Einschreibungen und **Kurse**, keine Kursmodule | **klar nicht ausgewiesen**: Verzeichnisrelease sieben Jahre alt; Quellcode verlangt Moodle 2.6 | Veraltet, teilweise duplizierte/deprecated User-Funktionen; keine passende Modul-API. |

## Einzelbefunde

### Sync Webservice — nur Modulposition, nicht Aufgabenverwaltung

Die registrierten Schreibfunktionen sind `local_course_add_new_course_module_url`,
`…_resource`, `…_directory`, `…_add_files_to_directory`,
`…_move_module_to_specific_position` und `…_add_new_section`. Damit sind
keine `assign`-Erzeugung, kein Modulname, kein `duedate` und keine
Abschlussfelder deklariert.
[Offizielle Funktionsliste und Testversionen](https://moodle.org/plugins/local_sync_service/2024061800/32386),
[vollständige Function-/Service-Registrierung](https://github.com/MoodleSync/sync-plugin/blob/v3.0.5/db/services.php)

Der Bewegungsendpunkt nimmt nur `cmid`, `sectionid` und optional `beforemod`;
die drei Erzeuger tragen `url`, `resource` beziehungsweise `directory` bereits
im Methodennamen und laden die jeweiligen Modulbibliotheken. Das belegt
ausschließlich die Teilabdeckung „vorhandene Aktivität umpositionieren“, nicht
deren Konfiguration aktualisieren.
[Parameter und Implementierung](https://github.com/MoodleSync/sync-plugin/blob/v3.0.5/externallib.php#L107-L470)

Die jüngste Verzeichnisversion nennt als getestet Moodle 3.11, 4.0, 4.1 und
4.2, **nicht 5.2**. Ihr mitgelieferter Dienst ist aktiviert,
`restrictedusers => 0`, erlaubt Uploads und Downloads und nimmt außerdem
`core_course_delete_modules` in die Dienstliste auf. Das ist eine breite,
zusätzliche Angriffs- und Wartungsfläche, selbst wenn eine Installation die
Funktionsliste nachträglich reduziert.
[Kompatibilitätsangabe](https://moodle.org/plugins/local_sync_service/2024061800/32386),
[Dienstkonfiguration](https://github.com/MoodleSync/sync-plugin/blob/v3.0.5/db/services.php#L85-L105)

### QBank Remote Manager — moderne Quiz-, keine Aufgaben-API

Die deklarierte einzige Modulerzeugung ist
`local_qbankremotemanager_upload_quiz`; ihr `config`-Parameter enthält
`quizname`, `courseid` und `section`, zusätzlich wird eine Fragen-XML aus dem
Draft-Bereich erwartet. Die Implementierung setzt `modulename = 'quiz'` und
ruft `add_moduleinfo()` für dieses Quiz auf. Weder Service-Registrierung noch
Parametervertrag enthalten `assign`, `duedate` einer Aufgabe oder
`completionsubmit` einer Aufgabe.
[Offizieller Plugin-Eintrag](https://moodle.org/plugins/local_qbankremotemanager),
[Service-Registrierung](https://github.com/Corso02/Qbank_Remote_manager/blob/main/db/services.php),
[Parameter und Quiz-Erzeugung](https://github.com/Corso02/Qbank_Remote_manager/blob/main/classes/external/qbankremotemanager_external.php#L91-L513),
[festes Modul `quiz`](https://github.com/Corso02/Qbank_Remote_manager/blob/main/classes/external/qbankremotemanager_external.php#L947-L983)

Das Verzeichnis nennt Moodle 4.1 oder neuer, aber keinen separaten 5.2-Test.
Der Endpunkt verlangt unter anderem `moodle/question:add`,
`moodle/question:editall`, `mod/quiz:addinstance` und `mod/quiz:manage`; für
eine Abhaklisten-Aufgabe wäre dies ein unnötig breiter Rechte- und
Dateiimportpfad.
[Kompatibilität und erforderliche Capabilities](https://moodle.org/plugins/local_qbankremotemanager),
[Capability-Prüfungen im Quellcode](https://github.com/Corso02/Qbank_Remote_manager/blob/main/classes/external/qbankremotemanager_external.php#L473-L495)

### Api Query — kein Schreib-Adapter

Das Plugin registriert genau `local_apiquery_execute_query` und
`…_list_queries`, beide als `type => 'read'` und mit der Capability
`local/apiquery:execute`. Die Aufrufe adressieren eine durch Administratoren
angelegte Abfrage per `shortname` und typisierten Namens-/Wert-Parametern;
keine Function nimmt eine Aktivitäts- oder Aufgabenstruktur entgegen.
[Offizieller Plugin-Eintrag](https://moodle.org/plugins/local_apiquery),
[Service-Registrierung](https://github.com/cesarmachado443/moodle-local_apiquery/blob/master/db/services.php),
[tatsächlicher Parametervertrag](https://github.com/cesarmachado443/moodle-local_apiquery/blob/master/classes/external.php#L56-L72)

Der aktuelle Validator verbietet `DELETE`, `UPDATE`, `INSERT` und `REPLACE`;
damit lassen sich die fünf gewünschten Schreiboperationen nicht über die
konfigurierte Abfrage ausführen. Dass der Executor noch einen DML-Zweig
enthält, ändert das nicht, weil er dieselbe Validierung unmittelbar vor der
Ausführung aufruft. Ein Direkt-SQL-Umweg wäre zudem keine Moodle-Modul-API und
würde Ereignisse, Validierung und Nebenwirkungen des Modul-Updatepfads
umgehen.
[Verbotsliste und Revalidierung](https://github.com/cesarmachado443/moodle-local_apiquery/blob/master/classes/sql_validator.php#L31-L119),
[Ausführungsablauf](https://github.com/cesarmachado443/moodle-local_apiquery/blob/master/classes/external.php#L75-L143)

### Zwei nahe Treffer mit anderem Objektmodell

* **Webservice manage sections** registriert create/delete/move/get/update
  ausschließlich für *course sections*. `update_sections` akzeptiert
  Abschnittsname, Summary, Sichtbarkeit, Highlight und Formatoptionen, danach
  `course_update_section()` — weder `cmid` noch ein Aktivitäts- oder
  Aufgabenfeld. Die `version.php` weist Version 2023042402 und nur die
  Mindestanforderung Moodle 3.3 aus; eine 5.2-Zusage fehlt.
  [Plugin-Eintrag](https://moodle.org/plugins/local_wsmanagesections),
  [Functions](https://github.com/corvus-albus/moodle-local_wsmanagesections/blob/master/db/services.php),
  [Parameter/Update](https://github.com/corvus-albus/moodle-local_wsmanagesections/blob/master/externallib.php#L499-L650),
  [Version](https://github.com/corvus-albus/moodle-local_wsmanagesections/blob/master/version.php)

* **eLeDia Webservicesuite** exponiert User-Updates, Einschreiben,
  Kurssuche/-update, Kursabschluss, Nutzeranlage, Notenabfrage und
  Kursduplizieren. Die registrierte Liste enthält keine Kursmodul- oder
  `mod_assign`-Function. Die aktive Quellbranch-Version ist von 2017, verlangt
  Moodle 2.6 und führt selbst deprecated Nutzer-Funktionen; der
  Verzeichniseintrag nennt zudem nur kommerzielle Zukunftswartung für Kunden.
  [Plugin-Eintrag und Funktionsliste](https://moodle.org/plugins/local_eledia_webservicesuite),
  [Service-Registrierung](https://github.com/eledia/local_eledia_webservicesuite/blob/v_31/local/eledia_webservicesuite/db/services.php),
  [Version](https://github.com/eledia/local_eledia_webservicesuite/blob/v_31/local/eledia_webservicesuite/version.php)

## Suchgrenze und negativer Befund

Die Suche im offiziellen Verzeichnis erfolgte über *Local plugins* mit den
Begriffen „webservice“, „API“, „course module“, „create assignment“, „update
module“ und „manage activities“. In die Tabelle kamen alle Treffer, deren
Verzeichnisbeschreibung eine eigene Webservice/API-Erweiterung und entweder
Modulerzeugung/-bewegung oder ein naheliegendes Update-Objekt versprach. Treffer
für reine Lese-, Authentifizierungs-, Protokoll-, Kurs-, Gruppen-, Quiz- oder
Abschnitts-APIs wurden nur aufgenommen, wenn die Quellen eine mögliche
Verwechslung mit einer der fünf Funktionen nahelegten.

Damit ist das negative Ergebnis bewusst begrenzt, aber belastbar: Im
offiziellen Verzeichnis wurde **kein** lokal installierbares Plugin mit
deklarierter `mod_assign`-Schreib-External-Function gefunden; insbesondere
keines mit Parametern für Namen, globale Fälligkeit, Abschlusskonfiguration
oder Anlage einer Aufgabe. Die Kompatibilitätsprüfung verschärft das Ergebnis:
der einzige direkte Kursmodul-Treffer weist Moodle 5.2 ausdrücklich nicht aus.
