# Moodle 5.2: Aufgaben per Webservice weiter verwalten

Stand: 19. Juli 2026. Geprüft wurden die Moodle-5.2-Entwicklerdokumentation,
der unveränderte Core-Zweig
[`MOODLE_502_STABLE`](https://github.com/moodle/moodle/tree/MOODLE_502_STABLE)
sowie die offiziellen Einträge des Moodle-Plugin-Verzeichnisses und deren
verlinkter Quellcode. „Aufgabe“ meint hier die Aktivitätsinstanz `mod_assign`,
nicht die Abgabe eines Schülers.

## Ergebnis und Empfehlung

Der vorhandene Core-Weg genügt für **Duplizieren**, **Verschieben** und den
**Trainer-Override eines individuellen Abschlussstatus**. Er genügt auch zum
**Umbenennen**, wenn `core_update_inplace_editable` zusätzlich in den eigenen
Dienst aufgenommen wird. Für das **globale Fälligkeitsdatum** einer Aufgabe und
das **Ändern ihrer Abschlusskonfiguration** gibt es im Moodle-5.2-Core dagegen
keine passende External-Function.

Empfehlung: Zuerst `core_update_inplace_editable` gezielt aktivieren und die
bereits aktive `core_courseformat_update_course` weiterverwenden. Falls ein
Kurzbefehl Fälligkeitsdatum oder Abschlussregel wirklich schreiben muss, ist ein
kleines, installationsspezifisches `local_…`-Plugin mit **einer engen eigenen
External-Function** die berechtigte und wartbare Alternative. Es soll die
reguläre Moodle-Modul-Aktualisierung kapseln, Kontext und
`moodle/course:manageactivities` prüfen und nicht direkt Datenbanktabellen
ändern. Moodle dokumentiert genau diesen Aufbau für lokale External-Functions
(Deklaration in `db/services.php`, Parameter-/Rückgabevertrag,
Kontext- und Capability-Prüfung). [Moodle-5.2-Anleitung „Writing a new
service“](https://moodledev.io/docs/5.2/apis/subsystems/external/writing-a-service)

| Bedarf | Einordnung | Geeigneter Weg | Befund |
| --- | --- | --- | --- |
| Namen einer vorhandenen Aufgabe ändern | (a) Core-External-Function | `core_update_inplace_editable(component=core_course, itemtype=activityname, itemid=cmid, value=…)` | Ja, nach Aktivierung im eigenen Dienst. |
| Fälligkeitsdatum `assign.duedate` ändern | (d) eigene External-Function erforderlich | Enger lokaler Update-Endpunkt | Kein Core-External-Function schreibt das globale Datum. |
| Abschlussregel einer Aufgabe konfigurieren | (b) nur UI/interne PHP-API | regulärer Modul-Updatepfad, durch lokalen Endpunkt gekapselt | Kein passender Core-External-Function. |
| Abschluss eines bestimmten Schülers als Lehrkraft überschreiben | (a) Core-External-Function | `core_completion_override_activity_completion_status` | Bereits im Dienst aktiviert. Das ändert den Schülerstatus, nicht die Abschlussregel. |
| Aufgabe duplizieren | (a) Core-External-Function | `core_courseformat_update_course(action=cm_duplicate)` | Bereits im Dienst aktiviert. |
| Aufgabe verschieben | (a) Core-External-Function | `core_courseformat_update_course(action=cm_move)` | Bereits im Dienst aktiviert. |
| Drittanbieter-Lokalplugin als Ersatz | (c) Plugin-External-Function, aber nicht 5.2-tauglich belegt | keines empfohlen | Der auffindbare Spezialfall ist nur bis Moodle 4.2 getestet; andere geprüfte Suites decken den Bedarf nicht ab. |

## Die vorhandenen Core-Functions

`core_courseformat_update_course` ist eine **Core-External-Function** und im
Core als Schreibfunktion registriert. Sie nimmt ausschließlich `action`,
`courseid`, Modul-/Abschnitts-IDs sowie optionale Zielpositionen entgegen;
kein Parameter ist ein Aufgaben-Einstellungsobjekt.
[Service-Registrierung](https://github.com/moodle/moodle/blob/MOODLE_502_STABLE/public/lib/db/services.php#L623-L630),
[Parameter und Ausführung](https://github.com/moodle/moodle/blob/MOODLE_502_STABLE/public/course/format/classes/external/update_course.php#L40-L119)

Ihre Core-Aktionen `cm_duplicate` und `cm_move` verwenden die Kursformat-Aktionen
und prüfen die Berechtigung zum Verwalten von Aktivitäten. Damit sind
Duplizieren und Verschieben über den vorhandenen Dienst abgedeckt.
[`cm_duplicate`](https://github.com/moodle/moodle/blob/MOODLE_502_STABLE/public/course/format/classes/stateactions.php#L538-L611),
[`cm_move`](https://github.com/moodle/moodle/blob/MOODLE_502_STABLE/public/course/format/classes/stateactions.php#L53-L118)

`core_completion_override_activity_completion_status` ist ebenfalls eine
**Core-External-Function**. Sie verlangt `userid`, `cmid` und den neuen Status,
prüft `moodle/course:overridecompletion` und ruft anschließend
`completion_info::update_state(..., true)` auf. Das ist der gewünschte
Trainer-Override pro Schüler, **keine** Änderung von
`completion`/`completionsubmit` oder anderen Regeln der Aufgabe.
[Service-Registrierung](https://github.com/moodle/moodle/blob/MOODLE_502_STABLE/public/lib/db/services.php#L483-L490),
[Implementierung](https://github.com/moodle/moodle/blob/MOODLE_502_STABLE/public/completion/classes/external.php#L125-L208)

## Kann `core_update_inplace_editable` Aufgaben umbenennen?

**Ja.** `core_update_inplace_editable` ist eine generische
**Core-External-Function**. Sie ruft den `inplace_editable`-Callback der
angegebenen Komponente auf. Der Callback von `core_course` akzeptiert
`itemtype=activityname` und delegiert an die Titel-Aktualisierung des
Kursmoduls. [Generischer Vertrag](https://github.com/moodle/moodle/blob/MOODLE_502_STABLE/public/lib/external/externallib.php#L437-L491),
[Callback](https://github.com/moodle/moodle/blob/MOODLE_502_STABLE/public/course/lib.php#L2787-L2798)

Diese Aktualisierung prüft im Modulkontext
`moodle/course:manageactivities` und ruft `set_coursemodule_name()` auf. Ein
Core-Test weist außerdem nach, dass genau dieser Aufruf den Namen der
Aktivitätsinstanz schreibt. Das trifft somit auch auf `assign` zu.
[Titel-Update](https://github.com/moodle/moodle/blob/MOODLE_502_STABLE/public/course/format/classes/output/local/content/cm/title.php#L211-L237),
[Core-Test](https://github.com/moodle/moodle/blob/MOODLE_502_STABLE/public/course/tests/courselib_test.php#L3126-L3150)

Die Function hat in ihrer Core-Registrierung **keinen** `services`-Eintrag,
nur `ajax => true`; sie gehört daher nicht automatisch zu einem selbst
konfigurierten External Service. Da sie in der aktivierten Funktionsliste des
Projekts nicht steht, muss ein Administrator sie ausdrücklich in diesen Dienst
aufnehmen und der Dienstbenutzer braucht die genannte Capability.
[Core-Registrierung](https://github.com/moodle/moodle/blob/MOODLE_502_STABLE/public/lib/db/services.php#L1889-L1897),
[Moodle-Dokumentation zu Funktionsdeklarationen und Services](https://moodledev.io/docs/5.2/apis/subsystems/external/writing-a-service#declare-the-web-service-function)

## Fälligkeitsdatum und Abschlusskonfiguration

Ein Core-Durchlauf über `mod/assign/db/services.php` zeigt für `mod_assign`
nur Lese-, Abgabe-, Bewertungs- und individuelle Verlängerungsfunktionen –
keine External-Function zum Aktualisieren einer Aufgabeninstanz. `duedate`
kommt dort beim Lesen der Aufgabe sowie bei individuellen Verlängerungen vor;
`save_user_extensions` schreibt also nicht das globale `assign.duedate`.
[Registrierte Assignment-Functions](https://github.com/moodle/moodle/blob/MOODLE_502_STABLE/public/mod/assign/db/services.php#L24-L287),
[globale Fälligkeit im Lesevertrag](https://github.com/moodle/moodle/blob/MOODLE_502_STABLE/public/mod/assign/externallib.php#L330-L563),
[individuelle Verlängerung](https://github.com/moodle/moodle/blob/MOODLE_502_STABLE/public/mod/assign/externallib.php#L1700-L1750)

Die UI verwendet dagegen interne PHP-APIs: `update_module()` macht die
Modul-/Berechtigungsprüfungen und ruft `update_moduleinfo()` auf;
`assign_update_instance()` delegiert anschließend an `assign::update_instance`.
Die Aufgabenform definiert unter anderem die Abschlussregel
`completionsubmit`. Das sind **(b) UI/interne PHP-APIs**, nicht von außen
freigegebene Webservice-Verträge.
[`update_module()`](https://github.com/moodle/moodle/blob/MOODLE_502_STABLE/public/course/lib.php#L2464-L2493),
[`assign_update_instance()`](https://github.com/moodle/moodle/blob/MOODLE_502_STABLE/public/mod/assign/lib.php#L231-L242),
[Abschlussregel im Formular](https://github.com/moodle/moodle/blob/MOODLE_502_STABLE/public/mod/assign/mod_form.php#L445-L471)

Folge: Ein lokaler Endpunkt sollte nicht eine allgemeine, ungetestete Kopie des
kompletten Formulars veröffentlichen. Er sollte nur die benötigten Felder
(`name`, `duedate`, gegebenenfalls klar benannte Abschlussfelder) annehmen,
die vorhandene Modul-Aktualisierung verwenden und die Rückgabe nachlesen. Das
grenzt die Upgrade-Fläche auf einen kleinen Adapter ein.

## Prüfbare Plugin-Alternativen

Das offizielle Verzeichnis führt **Sync Webservice**
(`local_sync_service`) als Plugin-External-Functions für das Anlegen bestimmter
Ressourcen und das Verschieben von Kursmodulen. Der Eintrag nennt jedoch nur
Tests bis Moodle 4.2.2; für Moodle 5.2 ist es daher keine erstklassig belegte,
empfehlbare Lösung. Außerdem erzeugt es URL, Datei/Ressource und Ordner – nicht
eine `assign`-Instanz mit den hier verlangten Einstellungen.
[Offizieller Plugin-Eintrag](https://moodle.org/plugins/local_sync_service)

Die ebenfalls im offiziellen Verzeichnis geführte **eLeDia
Webservicesuite** (`local_eledia_webservicesuite`) fügt zwar
Plugin-External-Functions hinzu, ihre veröffentlichte Funktionsliste betrifft
Benutzer, Einschreibungen, Kurse und Kursabschluss, nicht Aufgabenmodule.
Sie ist deshalb kein Kandidat für Namen, Fälligkeit, Abschlussregel,
Duplizieren oder Verschieben einer Aufgabe.
[Offizieller Plugin-Eintrag und Funktionsliste](https://moodle.org/plugins/local_eledia_webservicesuite)

Damit bleibt für Moodle 5.2 kein geprüftes, allgemeines Lokalplugin übrig,
das diesen Aufgaben-Änderungssatz als Plugin-External-Function anbietet. Ein
kleines eigenes `local_…`-Plugin ist gegenüber einem veralteten, breiten
Synchronisationsplugin die passendere Erweiterung.
