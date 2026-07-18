# Moodle 5.0/5.1: Kursmodule über Webservices

Stand: 18. Juli 2026. Diese Notiz untersucht **Moodle-Core** auf den Release-Zweigen
[`MOODLE_500_STABLE`](https://github.com/moodle/moodle/tree/MOODLE_500_STABLE) und
[`MOODLE_501_STABLE`](https://github.com/moodle/moodle/tree/MOODLE_501_STABLE).
Die 5.2-Dokumentation ist daher kein Verfügbarkeitsbeweis. Entscheidend für einen
Apple-Kurzbefehl ist zusätzlich die API-Dokumentation der konkreten Moodle-Instanz:
Eine Funktion muss dort vorhanden und in den gewählten externen Dienst aufgenommen sein;
ein Token trägt zudem die Rechte seines Moodle-Nutzers. Moodle beschreibt diese
Installationsdokumentation ausdrücklich als Live-Quelle und erklärt, dass Funktionen erst
über `db/services.php` registriert werden. [Externe Dienste](https://moodledev.io/docs/5.1/apis/subsystems/external),
[Funktionsdeklarationen](https://moodledev.io/docs/5.2/apis/subsystems/external/description).

Die für den MVP wesentlichen Registrierungen bestehen in beiden Zweigen: 5.1 führt
Abschluss-Override, Kursinhalte, Modul-Löschen und Gruppenfunktionen weiter und
registriert auch die Kursformat-Funktionen. [5.1: Core-Registrierung](https://github.com/moodle/moodle/blob/MOODLE_501_STABLE/public/lib/db/services.php#L475-L555),
[5.1: Kursformat-Registrierung](https://github.com/moodle/moodle/blob/MOODLE_501_STABLE/public/lib/db/services.php#L625-L650),
[5.1: Gruppen-Registrierung](https://github.com/moodle/moodle/blob/MOODLE_501_STABLE/public/lib/db/services.php#L1137-L1166).

`ajax: true` bedeutet: Moodle nutzt die Funktion für seine eingeloggte Weboberfläche.
Es ist **kein** Gegenbeweis gegen einen REST-Aufruf, aber auch keine Zusage, dass sie im
vorhandenen REST-Dienst freigeschaltet ist. Sie muss in der Live-API sichtbar bzw. dem
Dienst hinzugefügt werden. Moodle dokumentiert, dass dieselbe External-API sowohl AJAX
als auch Webservice-Clients bedienen kann. [AJAX-Leitfaden für 5.0](https://moodledev.io/docs/5.0/guides/javascript/ajax),
[Component Communication](https://moodledev.io/general/development/policies/component-communication).

## Was der Core tatsächlich anbietet

### Lesen

* `core_course_get_contents(courseid, options)` liefert Abschnitte und Module. Es kann
  unter anderem nach `cmid`, `sectionid`, `modname` oder `modid` filtern; die Definition
  ist in 5.0 und 5.1 registriert. Für den Shortcut eignet sich das, um die auswählbaren
  Vorgänge zu laden. [5.0: Parameter und Filter](https://github.com/moodle/moodle/blob/MOODLE_500_STABLE/course/externallib.php#L60-L162),
  [5.0: Registrierung](https://github.com/moodle/moodle/blob/MOODLE_500_STABLE/lib/db/services.php#L548-L556).
* `core_course_get_course_module(cmid)` gibt ein einzelnes Modul einschließlich Name,
  Typ, Instanz, Abschnitt, Gruppenmodus und Abschluss-Tracking zurück. Für einen
  Nutzer mit `moodle/course:manageactivities` ergänzt Moodle die editierbaren
  Moduldaten, **ändert** sie aber nicht. [5.0: Implementierung und Rückgabe](https://github.com/moodle/moodle/blob/MOODLE_500_STABLE/course/externallib.php#L2940-L3060).
* `core_completion_get_activities_completion_status(courseid, userid)` liefert die
  Abschlusszustände eines Nutzers im Kurs (Modul-ID, Zustand, Zeit, `overrideby`,
  Tracking). Für andere Nutzer verlangt Moodle `report/progress:view` und ggf. eine
  sichtbare gemeinsame Gruppe. Das ist die passende Lese-API für „Was fehlt diesem
  Schüler?“. [5.0: Registrierung](https://github.com/moodle/moodle/blob/MOODLE_500_STABLE/lib/db/services.php#L453-L459),
  [5.0: Rechteprüfung und Ergebnis](https://github.com/moodle/moodle/blob/MOODLE_500_STABLE/completion/classes/external.php#L210-L330).

### Abschließen und protokollieren

* `core_completion_override_activity_completion_status(userid, cmid, newstate)` setzt
  den Abschluss eines **angegebenen** Nutzers. Er gibt danach `cmid`, `userid`,
  `state`, `timecompleted`, `overrideby` und `tracking` zurück. Das ist die zentrale
  Kurzbefehlsoperation: ein Mehrfach-Abhaken ist mehrere REST-Aufrufe (oder ein
  Shortcut-Loop), nicht ein Core-Bulk-Endpunkt. Die Funktion benötigt
  `moodle/course:overridecompletion`; der Core speichert den Überschreibenden im
  Abschlussdatensatz. [5.0: Registrierung samt Capability](https://github.com/moodle/moodle/blob/MOODLE_500_STABLE/lib/db/services.php#L483-L490),
  [5.0: Parameter, Update und Rückgabe](https://github.com/moodle/moodle/blob/MOODLE_500_STABLE/completion/classes/external.php#L130-L205).
* `core_completion_update_activity_completion_status_manually(cmid, completed)`
  betrifft dagegen nur den Token-Nutzer selbst und nur manuelles Tracking. Er ist
  für Lehrkräfte, die Schüler abhaken, nicht die richtige Funktion. [5.0: Core-Code](https://github.com/moodle/moodle/blob/MOODLE_500_STABLE/completion/classes/external.php#L55-L124).

### Gruppen und Teilmengen

* `core_group_create_groups(groups[])` erzeugt Kursgruppen (mindestens `courseid`,
  `name`, `description`); die Antwort enthält die neue Gruppen-ID. Es verlangt
  `moodle/course:managegroups`. [5.0: Registrierung](https://github.com/moodle/moodle/blob/MOODLE_500_STABLE/lib/db/services.php#L1132-L1139),
  [5.0: Parameter, Rechte und Rückgabe](https://github.com/moodle/moodle/blob/MOODLE_500_STABLE/group/externallib.php#L68-L184).
* `core_group_add_group_members(members[])` nimmt Paare aus `groupid` und `userid`
  an. Das Mitglied muss im Kurs eingeschrieben sein; die Funktion gibt keinen Inhalt
  zurück. Damit kann ein Shortcut eine Ausnahmegruppe aus einer Schülerauswahl
  aufbauen. [5.0: Registrierung](https://github.com/moodle/moodle/blob/MOODLE_500_STABLE/lib/db/services.php#L1110-L1117),
  [5.0: Validierung und Rechte](https://github.com/moodle/moodle/blob/MOODLE_500_STABLE/group/externallib.php#L491-L563).
* Es gibt im Core jedoch keinen passenden REST-Endpunkt, der diese Gruppe als
  **Zugriffsrestriktion** in das Feld `availability` eines Kursmoduls schreibt.
  Die registrierten Kursformat-Schreiboperationen nehmen nur Aktion, Kurs-ID,
  betroffene IDs und optionales Ziel-Modul/-Abschnitt an; eine Availability-Regel
  ist kein Parameter. [5.0: `update_course`-Parameter](https://github.com/moodle/moodle/blob/MOODLE_500_STABLE/course/format/classes/external/update_course.php#L40-L68),
  [5.0: komplette Core-Registrierung der Kursformat-Aktionen](https://github.com/moodle/moodle/blob/MOODLE_500_STABLE/lib/db/services.php#L596-L621).

### Bearbeiten des Kursmoduls

Moodle 5.0 und 5.1 enthalten zwei, für die Weboberfläche geschriebene, Kursformat-
Funktionen. In der Administrationssuche muss nach **`core_courseformat`**, nicht nur
nach `core_course`, gesucht werden.

* `core_courseformat_update_course(action, courseid, ids[], targetsectionid?,
  targetcmid?)` kann mit `cm_show`, `cm_hide`, `cm_stealth`, `cm_duplicate`,
  `cm_delete`, `cm_moveleft`, `cm_moveright` und Gruppenmodus-Aktionen arbeiten.
  Der Rückgabewert ist ein Moodle-internes JSON für den Kurseditor, keine kleine
  „neue Modul-ID“-Antwort. Für den Shortcut sind Verbergen, Zeigen, Löschen und
  Duplizieren technisch möglich, **wenn** die Live-API die Funktion anbietet und
  der Dienst sie zulässt; nach dem Duplizieren muss der Shortcut das Rückgabe-JSON
  auswerten oder die Kursinhalte neu laden, um die neue `cmid` zu finden.
  [5.0: Registrierung](https://github.com/moodle/moodle/blob/MOODLE_500_STABLE/lib/db/services.php#L604-L610),
  [5.0: API-Signatur](https://github.com/moodle/moodle/blob/MOODLE_500_STABLE/course/format/classes/external/update_course.php#L40-L130),
  [5.0: Implementierung von Sichtbarkeit, Duplikat und Löschen](https://github.com/moodle/moodle/blob/MOODLE_500_STABLE/course/format/classes/stateactions.php#L418-L634).
* Das ältere `core_course_edit_module(action, id, sectionreturn?)` kennt ebenfalls
  `hide`, `show`, `stealth`, `duplicate`, `delete`, Einrückung und Gruppenmodus,
  ist in 5.0 aber bereits als veraltet markiert und soll in Moodle 6.0 wegfallen.
  Es gibt für `duplicate` HTML zurück und keine eindeutige neue Modul-ID. Daher
  nicht für einen langlebigen Shortcut einplanen. [5.0: Registrierung und
  Deprecation](https://github.com/moodle/moodle/blob/MOODLE_500_STABLE/lib/db/services.php#L623-L634),
  [5.0: Aktionen und Rückgabevertrag](https://github.com/moodle/moodle/blob/MOODLE_500_STABLE/course/externallib.php#L3706-L3854).
* Umbenennen ist in keinem der erlaubten `stateactions` enthalten. Auch die
  Kursformat-API hat kein generisches „update module settings“-Schema. Der Name
  wird daher zunächst im Moodle-Formular geändert; ein eigener External-Service
  müsste `update_moduleinfo()` bzw. die Modulform korrekt kapseln. [5.0:
  vollständige Aktionsliste](https://github.com/moodle/moodle/blob/MOODLE_500_STABLE/course/format/classes/stateactions.php#L53-L1210).
* `core_course_delete_modules(cmids[])` ist eine stabile, token-fähige Core-Funktion
  zum Löschen und benötigt `moodle/course:manageactivities`. Sie ist als
  Aufräumoperation brauchbar, für den täglichen Ablauf aber bewusst nicht im
  Shortcut-Menü vorzusehen. [5.0: Registrierung](https://github.com/moodle/moodle/blob/MOODLE_500_STABLE/lib/db/services.php#L523-L530),
  [5.0: Implementierung](https://github.com/moodle/moodle/blob/MOODLE_500_STABLE/course/externallib.php#L2452-L2512).

### Neu anlegen

`core_courseformat_new_module(courseid, modname, targetsectionid, targetcmid?)`
existiert in 5.0 und 5.1. Es erzeugt aber nur Aktivitäten, die `FEATURE_QUICKCREATE`
unterstützen. Im Core-Branch 5.0 unterstützt von den mitgelieferten Modulen nur
`mod_subsection` diese Eigenschaft; eine Seite, URL, Aufgabe oder ein „leerer
Abhak-Platzhalter“ wird damit nicht zuverlässig erstellt. Außerdem setzt die
Funktion keine Bezeichnung, Abschlussregel oder Availability-Bedingung.
[5.0: Registrierung](https://github.com/moodle/moodle/blob/MOODLE_500_STABLE/lib/db/services.php#L596-L603),
[5.0: Prüfung auf Quick Create](https://github.com/moodle/moodle/blob/MOODLE_500_STABLE/course/format/classes/external/new_module.php#L38-L138),
[5.0: Core-Modul mit `FEATURE_QUICKCREATE`](https://github.com/moodle/moodle/blob/MOODLE_500_STABLE/mod/subsection/lib.php#L44-L51).

## Bewertung für den Abhaklisten-MVP

| Bedarf | Einordnung | Praktische Konsequenz |
| --- | --- | --- |
| Kursmodule/Vorlagen lesen; Schüler und deren Abschlussstände laden | **Für MVP per Shortcut möglich** | `core_course_get_contents` und `core_completion_get_activities_completion_status`; Live-API und Rechte vorab testen. |
| Einen oder mehrere ausgewählte Schüler als erledigt/offen markieren; wer/wann überschrieben hat zurückerhalten | **Für MVP per Shortcut möglich** | Pro Schüler `core_completion_override_activity_completion_status`; kein Bulk-Endpunkt, aber für Klassengröße praktikabel. |
| Ausnahmegruppe erzeugen und Schüler hineinnehmen | **Für MVP per Shortcut möglich** | `core_group_create_groups` plus `core_group_add_group_members`; Gruppe allein beschränkt noch keine Aktivität. |
| Vorhandenes Modul verstecken/zeigen, duplizieren, verschieben oder löschen | **Technisch per Shortcut möglich, aber nur nach Live-Test** | `core_courseformat_update_course` ist eine UI-nahe AJAX-API mit JSON-Rückgabe. Nicht als einzige, langfristige Grundlage behandeln. |
| Titel, Abschlussregel oder Zugriffsrestriktionen einer Vorlage ändern | **Nur Moodle-UI** | Der Core liefert dafür in 5.0/5.1 keinen passenden generischen REST-Vertrag. |
| Eine neue allgemeine Moodle-Aktivität mit Titel, manuellem Abschluss und Gruppen-/Schülerrestriktion vollständig anlegen | **Nur eigene Erweiterung** | Ein kleines Local-Plugin könnte eine schmale, berechtigte Funktion anbieten; `core_courseformat_new_module` reicht nur für Quick-Create-Module. |
| „Alle ausgewählten Schüler“ in einem atomaren Abschlussaufruf setzen | **Nur eigene Erweiterung** | Der vorhandene Override ist absichtlich ein Nutzer-Modul-Paar pro Aufruf. |

## Konsequenz

Ein sinnvoller erster Pilot kann eine im Kurs manuell angelegte, vorbereitete
Aktivität nutzen: Der Shortcut liest Kurs, Schüler und Abschlussstatus und setzt
Abschlüsse. Das erfüllt den zeitkritischen Teil ohne Plugin. Die Anlage samt Titel
und gezielter Sichtbarkeit bleibt zunächst Moodle-UI. Wenn genau diese Anlage auf
dem iPhone zwingend wird, ist ein kleines Local-Plugin mit wenigen, eng
berechtigten External-Functions die saubere nächste Stufe – nicht direkte
Datenbankzugriffe.
