# Moodle 5.2: Was `core_courseformat_new_module` neu anlegen kann

Stand: 19. Juli 2026. Diese Notiz prüft die offizielle Moodle-5.2-Dokumentation
und den unveränderten Core-Zweig
[`MOODLE_502_STABLE`](https://github.com/moodle/moodle/tree/MOODLE_502_STABLE).
Sie beantwortet nur die Frage nach **neuen Kursmodulen**, nicht nach der
instanzspezifischen Freigabe eines Webservice in einem Moodle-Dienst.

## Ergebnis

`core_courseformat_new_module` ist **kein allgemeiner Endpunkt zum Anlegen einer
Aktivität oder Ressource**. Er akzeptiert ausschließlich ein `modname`, dessen
Modul `FEATURE_QUICKCREATE` mit `true` meldet. Im mitgelieferten Moodle-5.2-Core
ist das genau ein Kursmodul:

| Typ | `modname` | Kann der Endpunkt es erzeugen? | Ergebnis der Anlage |
| --- | --- | --- | --- |
| Unterabschnitt | `subsection` | Ja | Neuer Unterabschnitt mit dem festen Sprachstring „New subsection“ (bzw. der deutschen Übersetzung). |
| Page, Datei, Ordner, URL, Text- und Medienbereich, Buch | `page`, `resource`, `folder`, `url`, `label`, `book` | Nein | Fehler „does not support quick creation“. |
| Aufgabe, Test, Forum, Abstimmung usw. | z. B. `assign`, `quiz`, `forum`, `choice` | Nein | Ebenfalls nicht über diesen Endpunkt neu anlegbar. |

Der Grund ist überprüfbar: Eine Volltextsuche in allen produktiven
`public/mod/*/lib.php` des 5.2-Core findet nur
[`mod_subsection`](https://github.com/moodle/moodle/blob/MOODLE_502_STABLE/public/mod/subsection/lib.php#L31-L52)
mit `FEATURE_QUICKCREATE => true`. Der offizielle PHPUnit-Test verwendet
`subsection` als positiven Fall und `book` als ausdrücklich abgewiesenen
Gegenfall. [Test](https://github.com/moodle/moodle/blob/MOODLE_502_STABLE/public/course/format/tests/external/new_module_test.php#L45-L120)

Ein zusätzlich installiertes Modul *kann* die Eigenschaft selbst implementieren.
Dann wäre sein `modname` ebenfalls möglich; das ist aber eine Eigenschaft genau
dieser Installation und keine Moodle-Core-Zusage.

## Vertrag und Grenzen des Endpunkts

Die vollständige Eingabe von `core_courseformat_new_module` lautet
`courseid`, `modname`, `targetsectionid` und optional `targetcmid`. Die
Implementierung prüft sowohl `FEATURE_QUICKCREATE` als auch, ob das Kursformat
komponentenfähig ist, bevor sie die normale Modul-Anlage aufruft.
[Webservice-Parameter und Prüfung](https://github.com/moodle/moodle/blob/MOODLE_502_STABLE/public/course/format/classes/external/new_module.php#L38-L139)

Damit gibt es keine Aufrufparameter für Titel, Inhalt, Dateien, Abschlussregeln,
Verfügbarkeitsbedingungen oder Sichtbarkeit. Moodle erzeugt die Modulinfo aus
Defaults. Falls ein Modul einen `quickcreatename`-Sprachstring liefert, setzt es
genau diesen Namen; für die Sichtbarkeit übernimmt es den Wert der Zielsektion.
[Default-Erzeugung in `prepare_new_moduleinfo_data`](https://github.com/moodle/moodle/blob/MOODLE_502_STABLE/public/course/modlib.php#L960-L1025)

Die offizielle 5.2-Entwicklerdokumentation beschreibt denselben Mechanismus:
`[modname]_supports()` meldet Modulmerkmale; `FEATURE_QUICKCREATE` ist die
Ausnahme für eine Anlage ohne vorheriges Formular. Die regulären
`[modname]_add_instance()`-, Update- und Delete-Funktionen bleiben ansonsten
formulargetrieben. [Activity modules, Moodle 5.2](https://moodledev.io/docs/5.2/apis/plugintypes/mod#activity-module-support-functions)

Praktische Folge: Ein neuer Unterabschnitt kann anschließend über
`core_courseformat_update_course` mit `cm_hide`/`cm_show` verborgen bzw. gezeigt
werden, aber damit lässt sich weder sein Titel noch ein Arbeitsinhalt setzen.
Die Sichtbarkeitsaktionen sind im Core separat implementiert.
[`cm_show` und `cm_hide`](https://github.com/moodle/moodle/blob/MOODLE_502_STABLE/public/course/format/classes/stateactions.php#L423-L453)

## Pilotversuch im Moodle-Testkurs

Am 19. Juli 2026 wurde `subsection` im Abschnitt „Allgemeines“ per
`core_courseformat_new_module` angelegt. Der neue Kursmodul-Datensatz war über
`core_course_get_contents` als `modname: subsection` auffindbar. Nach
`core_courseformat_update_course(action=cm_hide)` lieferte dieselbe API
`visible: 0`: Teilnehmer sehen das Modul nicht.

Der Unterabschnitt ist jedoch kein Textspeicher. Sein Eintrag enthält weder
`description`, `contents` noch eine URL. Moodle erzeugt lediglich eine delegierte
Untersektion; im Kurszustand steht dort `hassummary: false`, und ein gezieltes
`core_course_get_contents` für diese Sektion liefert `summary: ""` und keine
Module. Ohne einen weiteren Schreibweg kann der Kurzbefehl daher weder die
Stundenzeiten hineinschreiben noch sie später als Stundenraster auslesen.

Die `cm_hide`-Antwort enthielt im Testkurs trotz der wirksamen Sichtbarkeitsänderung
eine `sectionnotexist`-Meldung. Jede Sichtbarkeitsänderung sollte der Kurzbefehl
deshalb durch einen anschließenden Leseaufruf verifizieren, statt allein auf den
Rückgabetext zu vertrauen.

## Andere Core-Webservices zum Erzeugen

Im Moodle-5.2-Core gibt es **keinen alternativen generischen Webservice**, der
eine beliebige Ressourcen- oder Aktivitätsinstanz mit Name und Inhalt erzeugt.
`core_courseformat_new_module` löste in Moodle 5.0 den älteren
`core_courseformat_create_module` ab; der Wechsel betrifft nur die Zielangabe
(Abschnitts-ID statt Abschnittsnummer), nicht den Quick-create-Vorbehalt.
[Developer update](https://moodledev.io/docs/5.0/devupdate#new-core_courseformat_new_module-webservice)

Einzelne Modul-Webservices erzeugen fachliche *Inhalte innerhalb einer vorhandenen
Instanz* (etwa Forumsdiskussionen, Datenbank- oder Glossareinträge) oder
konfigurieren Spezialobjekte. Sie erzeugen nicht das Kursmodul selbst. Ebenso
bearbeitet `core_courseformat_update_course` vorhandene Module; sein Vertrag
enthält nur Aktion, Kurs, betroffene IDs und optionale Zielposition – kein
Einstellungsobjekt für Modulname oder Intro/Inhalt.
[Parameter von `update_course`](https://github.com/moodle/moodle/blob/MOODLE_502_STABLE/public/course/format/classes/external/update_course.php#L40-L68)

## Konsequenz für die Planung

* Einen neuen Arbeitsgegenstand direkt aus dem Kurzbefehl als Page, Datei, URL,
  Aufgabe oder Text-/Medienbereich anzulegen, ist mit den vorhandenen Core-
  Webservices nicht möglich.
* Für Schülertransparenz können bestehende Vorlagen oder manuell erstellte
  Kursmodule zuverlässig mit `cm_show` und `cm_hide` gesteuert werden.
* Falls die mobile Anlage mit frei wählbarem Titel/Inhalt erforderlich wird,
  braucht sie einen kleinen eigenen External-Service (oder einen bewusst eng
  getesteten Drittanbieter-Plugin-Endpunkt). Dieser sollte die Modul-Formdaten
  kapseln, statt direkt Datenbanktabellen zu beschreiben.
