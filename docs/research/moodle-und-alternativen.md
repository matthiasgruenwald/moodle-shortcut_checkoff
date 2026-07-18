# Moodle-Abhaklisten ohne Plugin: Recherche und Empfehlung

Stand: 18. Juli 2026  
Frage: Welche Lösung erfüllt das Abhaklisten-System im bestehenden Moodle-Kurs ohne neu zu installierendes Moodle-Plugin am besten?

## Ergebnis

**Moodle-Kernfunktionalität ist die klare erste Wahl.** Jeder **Vorgang** wird als sehr schlanke Kursaktivität bzw. Ressource mit manuell nachverfolgtem Aktivitätsabschluss angelegt. Die vorhandene **Kursmitgliedschaft** liefert dabei ohne Namenspflege die Schülerliste. Beide Lehrkräfte arbeiten im selben Kurs und können im Aktivitätsabschlussbericht den Abschluss für Schüler setzen; Moodle hält dabei den auslösenden Nutzer, den betroffenen Schüler und den Zeitpunkt als Ereignis fest.

Für den schnellen Einsatz auf dem iPhone ist ein zweistufiger Weg sinnvoll:

1. **Pilot ohne Automatisierung:** Vorgänge im Kurs anlegen und im Moodle-Web bzw. in der Moodle-App über den Aktivitätsabschlussbericht abhaken. Damit werden Rollen, Sichtbarkeit, Abhakprotokoll und die tatsächliche Bedienzeit mit echten Kursdaten validiert.
2. **Erst danach ein Kurzbefehl:** Ein auf ein Lehrkraftkonto beschränkter Moodle-Webservice kann die Teilnehmer und Abschlusszustände laden und ausgewählte Schüler nacheinander per `core_completion_override_activity_completion_status` abhaken. Apple Kurzbefehle kann dafür HTTPS-APIs per `GET`, `POST`, `PUT`, `PATCH` oder `DELETE` aufrufen. Das ist eine Beschleunigung, nicht die Grundlage des Systems.

Die Lösung deckt den MVP weitgehend ab. Eine wichtige Einschränkung bleibt: Ein Vorgang, der **nur** eine frei gewählte Teilmenge der Klasse betrifft, muss für die anderen Schüler verborgen werden. Ohne Plugin gelingt das nur durch zusätzliche Moodle-Gruppen und Zugriffsrestriktionen je Vorgang – oder durch eine bewusst akzeptierte Anzeige als „nicht relevant“. Das ist der zentrale Pilotpunkt, bevor eine endgültige Architektur festgelegt wird.

## Abgleich mit den Anforderungen

| Anforderung | Moodle-Kernansatz | Bewertung |
| --- | --- | --- |
| Bestehende Schülerliste | Kurs-Teilnehmer sind durchsuch- und filterbar; Einschreibungsänderungen wirken im Kurskontext. | Erfüllt |
| Zwei Lehrkräfte parallel | Trainer und nicht-bearbeitende Trainer dürfen den Aktivitätsabschlussbericht sehen; die Abschluss-Überschreibung ist für diese Rollen standardmäßig vorgesehen. | Erfüllt, gleichzeitige Änderungen im Pilot testen |
| Einzelne Schüler abhaken | Trainer können im Aktivitätsabschlussbericht die Abschlussfelder eines Schülers setzen. | Erfüllt |
| Mehrere Schüler für denselben Vorgang | Im Bericht per wiederholtem Antippen; mit einem Kurzbefehl lassen sich die gewählten Schüler nacheinander über die Kern-Webservice-Funktion setzen. | Erfüllt, aber die Standardoberfläche ist kein echtes Mehrfachauswahl-Formular |
| Offene Vorgänge je Schüler bzw. Vorgang | Der Abschlussbericht bildet Schüler × Aktivität ab; im Zuordnungsmodell ist „offen“ der nicht gesetzte Abschluss. Die Webservice-Funktion `core_completion_get_activities_completion_status` liefert die Zustände eines Nutzers im Kurs. | Erfüllt, Export/komfortabler Filter ist später zu testen |
| Schülertransparenz | Schüler sehen auf der Kursseite ihren eigenen Abschlussstatus; Moodle beschreibt den Aktivitätsabschluss ausdrücklich als leicht sichtbare Fortschritts-Checkliste. | Erfüllt für alle für den Schüler sichtbaren Vorgänge |
| Offene und erledigte eigene Vorgänge filtern | Moodle zeigt den Status an; ein expliziter Filter „nur offen“ ist in der Kern-Kursansicht nicht als gesicherte Funktion belegt. Ein Kurzbefehl oder eine gezielte Kursstruktur kann dies ergänzen. | Teilweise erfüllt |
| Abhakprotokoll | Das Kernereignis `course_module_completion_updated` enthält den handelnden Nutzer, betroffenen Nutzer, Modul und Abschlusszustand. Kurslogs sind nach Nutzer, Datum, Aktivität und Aktion filter- und exportierbar. | Erfüllt, Log-Aufbewahrung mit Administration prüfen |
| iPhone | Moodle-App unterstützt Abschlussstatus und Aufgabenbewertung unterwegs. Der Webservice kann optional aus Apple Kurzbefehle aufgerufen werden. | Erfüllt, Bedienzeit im Pilot messen |
| Vorhandene bzw. später installierbare „Fortschrittsliste“ | Das contributed Plugin **Checklist** (`mod_checklist`) bündelt mehrere Vorgänge zu einer Liste, bietet Schülerfortschritt, Lehrkraftbericht und Gruppenfilter. Es ist jedoch kein Moodle-Kernbestandteil und seine mobile externe Schnittstelle kann nur den eigenen Status ändern. | Mögliche Alternative, aber keine MVP-Voraussetzung |

## Empfohlenes Moodle-Modell

### Vorgang als Kursaktivität

Für einen neuen Vorgang wird eine einfache **Seite** oder **URL** (bei Bedarf auch eine inhaltslose Aufgabe) im Kurs erstellt und die Abschlussverfolgung aktiviert. Die Aktivität trägt den klaren Titel, etwa „Elternbrief Klassenfahrt zurückgeben“. Die Aktivität selbst enthält nur die Information, die Schüler sehen sollen; keine unnötigen Eltern- oder Gesundheitsdaten.

Die Lehrkraft setzt den Abschluss für die Schüler, bei denen der Zettel eingegangen ist. Moodle dokumentiert, dass Lehrkräfte mit der Fähigkeit zum Überschreiben den Aktivitätsabschluss im Bericht im Namen von Schülern setzen können; die Fähigkeit ist für beide üblichen Trainerrollen standardmäßig aktiviert. Im Bericht erhalten durch Lehrkräfte gesetzte Status eine Kennzeichnung.

Der Ansatz benutzt keine Bewertung, keine Datei und keine Frist. Eine **Aufgabe ohne Einreichungsarten** ist nur dann die bessere Variante, wenn die bewährte Aufgaben-Gradiertabelle auf iPhone oder Desktop wesentlich schneller ist: Moodle unterstützt solche Offline-Aufgaben ausdrücklich und lässt die Liste der Nicht-Eingereichten filtern. Sie vermischt den administrativen Eingang aber mit Bewertungsdaten und ist daher nicht der Standardvorschlag.

### Teilmengen und Gruppen

Für einen Vorgang an die ganze Klasse reicht die Aktivität allein. Betrifft er nur bestimmte Schüler, darf er nicht für alle anderen als offen erscheinen. Die belastbare Moodle-Mittel ist eine Vorgangsgruppe mit genau diesen Schülern und eine Gruppen-Zugriffsrestriktion an der Aktivität. Moodle-Aufgaben unterstützen Gruppen; die allgemeine Verfügbarkeit sollte in der konkreten Moodle-Version im Pilot für Seite/URL geprüft werden.

Das ist funktional korrekt, kostet aber beim Erstellen Zeit. Deshalb ist die Frage „Wie oft sind Vorgänge nur für eine Teilmenge?“ entscheidend für das nächste Ticket. Bei häufiger Teilmengennutzung sollte ein Kurzbefehl die Gruppenanlage und Mitgliederzuordnung übernehmen können; ohne diesen Beschleuniger bleibt der Ablauf auf dem iPhone voraussichtlich zu schwerfällig.

### Kurzbefehl und Webservice: minimaler Berechtigungsumfang

Moodle bietet ein Webservice-Framework; die API-Dokumentation der konkreten Installation liegt unter *Website-Administration → Server → Webservices → API-Dokumentation*. Für den Kurzbefehl sollten nur notwendige Funktionen in einem eigenen Dienst aktiviert werden, insbesondere:

- `core_completion_get_activities_completion_status` für die eigene, gefilterte Anzeige;
- `core_completion_override_activity_completion_status` für das Abhaken eines ausgewählten Schülers durch eine Lehrkraft;
- gegebenenfalls eine vorhandene, rollenbeschränkte Teilnehmer-Abfrage.

`core_completion_update_activity_completion_status_manually` ist hierfür **nicht** passend: Es aktualisiert nur den aktuellen Nutzer. Der Override-Endpunkt ist der Kernendpunkt für Traineraktionen auf andere Schüler.

Der Zugriffstoken gehört ausschließlich auf die verwalteten Geräte der Lehrkräfte, darf nicht in einen geteilten Kurzbefehl oder in Schülergeräte gelangen und muss bei Geräteverlust widerrufen werden. Vor Freigabe sind die Fähigkeiten des Dienstnutzers und die Rückgaben mit einem Testkurs zu prüfen. Ein Kurzbefehl ist kein Ersatz für eine Server-seitige Rechteprüfung; Moodle muss jede Aktion anhand der Kursrolle autorisieren.

### Grenze des Kern-Webservice für die Vorgangsverwaltung

Für einen Apple-Kurzbefehl ist der Kernendpunkt `core_completion_override_activity_completion_status` geeignet: Er überschreibt den Abschluss eines bestimmten Schülers in einer vorhandenen Aktivität. Moodle dokumentiert jedoch keinen gleichwertigen, stabilen Kern-Webservice zum Anlegen einer beliebigen Kursaktivität samt Titel, Abschlussregel und Zugriffsrestriktionen. Die ältere MoodleDocs-Funktionsliste führt `core_course_edit_module` als Bearbeitung vorhandener Module auf, doch die API-Dokumentation der konkreten Schulinstanz listet ihn nicht. Damit ist er dort nicht als verfügbarer Endpunkt nutzbar. `core_course_duplicate_course` kopiert nur einen ganzen Kurs, nicht eine einzelne Aktivität.

Die Schülerauswahl kann für Ausnahmefälle teilweise vorbereitet werden: `core_group_create_groups` und `core_group_add_group_members` legen Gruppen an und füllen sie. Das Verknüpfen einer solchen Gruppe als konkrete Zugriffsrestriktion einer neuen Aktivität ist aber keine dokumentierte Kern-Webservice-Operation. Ohne eigene Erweiterung ist daher der belastbare Zuschnitt:

1. Lehrkraft erstellt oder dupliziert den schlanken **Vorgang** in Moodle selbst; eine vorgefertigte, unsichtbare Vorlagenaktivität reduziert die Eingaben.
2. Der Kurzbefehl liest Teilnehmer und Abschlusszustände und setzt für vorhandene Vorgänge die gewählten Abschlüsse – je Schüler ein Override-Aufruf; ein Kern-Bulk-Endpunkt ist nicht belegt.
3. Teilmengenvorgänge bleiben die Ausnahme und erhalten ihre Voraussetzung oder Gruppenrestriktion zunächst im Moodle-UI.

Das konkrete, installationsspezifische API-Angebot muss vor dem Pilot in *Website-Administration → Server → Webservices → API-Dokumentation* gegen die dortige Moodle-Version geprüft werden.

## Prüffund: „Fortschrittsliste“ / Checklist

Die im deutschsprachigen Moodle-Kontext teils als **„Fortschrittsliste“** bezeichnete Aktivität ist sehr wahrscheinlich das contributed Plugin **Checklist** (`mod_checklist`) von Davo Smith – nicht die Moodle-Kernfunktion „Aktivitätsabschluss“. Die offizielle Moodle-Dokumentation bezeichnet es ausdrücklich als *add-on*; die Schnellhilfe sagt ebenfalls, dass Aktivität und zugehöriger Block vom Administrator aus dem Plugin-Verzeichnis installiert werden müssen. Es darf deshalb weder für den MVP vorausgesetzt noch über die vorhandenen Webservice-Rechte „nachinstalliert“ werden. Falls es auf der Schulinstanz bereits vorhanden ist oder später bewusst genehmigt wird, ist es eine ernsthafte Vergleichsoption. Der aktuelle Quellstand deklariert Unterstützung für Moodle 4.1 bis 5.2; die konkrete Moodle-Version der Schule und die installierte Plugin-Version müssen dennoch geprüft werden.

### Passung zu den Arbeitsabläufen

- **Schüleransicht und Transparenz:** Eine Checklist enthält mehrere Einträge und zeigt dem Schüler seine eigene Liste sowie einen Fortschrittsprozentsatz; optional gibt es einen Fortschrittsbalken als Kursblock. Schüler können – wenn die Einstellung es erlaubt – selbst abhaken oder private eigene Punkte ergänzen. Für den beschriebenen Zweck müsste die Liste auf *nur Lehrkräfte markieren* gestellt werden, damit die Rückgabe eines Elternbriefs nicht vom Schüler selbst bestätigt wird.
- **Lehrkraftansicht und Protokoll:** Die Rolle benötigt `mod/checklist:updateother` zum Markieren für andere und `mod/checklist:viewreports` für den Bericht. Die Lehrkraft öffnet im Bericht jeweils einen Schüler, setzt für die Listeneinträge Ja/Nein und speichert. Die Datenbank speichert pro Eintrag und Schüler unter anderem `teacherid` und `teachertimestamp`; zusätzlich erzeugt der Quellcode beim Speichern ein Ereignis mit handelnder Lehrkraft (`userid`) und betroffenem Schüler (`relateduserid`). Das ist für „wer, wen, wann“ belastbar, aber es ist kein bequemes, unveränderliches Verlaufstagebuch pro einzelnem Häkchen: erneutes Umschalten überschreibt den aktuellen Markierungsdatensatz.
- **Mehrere Schüler und Gruppen:** Im Standardbericht ist die Bedienung schülerzentriert, nicht ein vorgangszentriertes Mehrfachauswahl-Formular: Für einen Vorgang bei vielen Schülern müssten die Schüler nacheinander geöffnet und gespeichert werden. Der Bericht kann jedoch nach Moodle-Gruppen gefiltert werden; dies ist im Plugin mit automatisierten Tests für getrennte und sichtbare Gruppen belegt. Für den häufigsten Fall „ein Zettel für die ganze Klasse“ erleichtert das die Auswahl, ersetzt aber keinen Sammel-Button.
- **iPhone:** Das Plugin registriert eine eigene Ansicht für die offizielle Moodle-App; das Plugin-Verzeichnis führt Mobile-App-Unterstützung. Für Schüler ist die Funktion `mod_checklist_update_item_state` im offiziellen mobilen Dienst verfügbar. Das ist ein guter Hinweis für die Schüleransicht, aber kein Beleg dafür, dass der Lehrkraftbericht auf dem iPhone schnell genug ist – das muss ein Pilot mit realer Klassengröße messen.

### API- und Kurzbefehl-Grenze

Der aktuelle Plugin-Quellcode deklariert nur zwei externe Funktionen: eine für einen Schülerkommentar und `mod_checklist_update_item_state`. Letztere fordert ausdrücklich `mod/checklist:updateown`, verwendet zwingend den angemeldeten Nutzer als Ziel und ist nur für den offiziellen mobilen Dienst freigegeben. Eine dokumentierte externe Funktion zum Markieren eines **anderen** Schülers durch eine Lehrkraft oder zum Auslesen/Setzen einer Liste in einem Apple-Kurzbefehl ist dort nicht vorhanden. Eine solche Beschleunigung würde daher eine Plugin-Erweiterung bzw. einen zusätzlichen, serverseitig gepflegten Webservice verlangen – genau das soll zunächst vermieden werden.

**Konsequenz für den Vergleich im Testkurs:** Die Fortschrittsliste passt besonders gut, wenn ein Schüler viele wiederkehrende Punkte als eigene Fortschrittsliste sehen soll. Für die zentrale Kernhandlung „neuen Zettel sofort anlegen und denselben Zettel rasch bei vielen Schülern abhaken“ ist ihr vorhandenes Lehrkraft-UI nach den Quellen nicht eindeutig schneller als Aktivitätsabschluss; der fehlende Lehrkraft-Webservice spricht zusätzlich gegen einen Kurzbefehls-MVP. Diese Abwägung muss im Testkurs anhand der tatsächlichen iPhone-Bedienzeit entschieden werden.

## Nicht empfohlene Kernoptionen

### Moodle-Datenbankaktivität

Die Datenbankaktivität kann frei gestaltete, durchsuchbare Einträge und Vorlagen abbilden. Sie ist daher interessant, wenn man eine eigene Tabelle mit Feldern wie Schüler, Vorgang, Status und Zeitpunkt braucht. Sie erfüllt hier aber die private Schüleransicht nicht sauber: Die offizielle FAQ nennt „Eintrag muss genehmigt werden und nie genehmigen“ als Weg, dass Schüler nur eigene Einträge sehen. Das setzt voraus, dass der Schüler selbst Eigentümer des Eintrags ist; von Lehrkräften angelegte Abhakdatensätze wären nicht natürlich dem jeweiligen Schüler zugeordnet. Zudem müssten Lehrkräfte Einträge je Schüler erzeugen, was den schnellen Mehrfachablauf gerade verschlechtert.

**Entscheidung:** Nicht als MVP-Kern verwenden.

### Schlanke Alternative: selbst gehostete Nextcloud-Tabellen

Eine von der Schule bereits betriebene Nextcloud-Instanz wäre datenschutzrechtlich grundsätzlich eher prüfbar als ein neuer US-SaaS-Dienst, weil Betrieb, Auftragsverarbeitung und Speicherort lokal entschieden werden können. Sie wäre aber trotzdem eine zusätzliche Datenbank mit eigener Nutzer- und Berechtigungsverwaltung: Nextcloud-Nutzer und Gruppen müssen angelegt bzw. gepflegt werden. Moodle-Kursmitgliedschaft und die Schüleransicht würden nicht automatisch folgen.

Damit verschiebt diese Variante genau die Probleme, die Moodle bereits löst. Sie ist nur eine Rückfalloption, falls der Pilot zeigt, dass Abschlussbericht und Gruppenrestriktionen den Unterrichtsablauf nicht schnell genug tragen **und** die Schule einen genehmigten Nextcloud-Betrieb mit passender Auftragsverarbeitung, Identitätssynchronisation und rollenbasierter Sichtbarkeit bereitstellt.

**Entscheidung:** Nicht parallel aufbauen; Moodle zuerst pilotieren.

## Datenschutzrahmen

Eine Liste „Schüler X hat Elternbrief Y noch nicht abgegeben“ verarbeitet personenbezogene Daten. Die DSGVO verlangt Zweckbindung, Datenminimierung, Speicherbegrenzung sowie angemessene Sicherheit und Vertraulichkeit. Für den MVP folgt daraus:

- nur die bestehenden Moodle-Konten und den minimalen Vorgangstitel verwenden;
- keine sensiblen Gründe oder Details in Titel, Beschreibung oder Feedback speichern;
- Vorgänge nach dem schulisch festgelegten Zweck bzw. Aufbewahrungszeitraum löschen oder archivieren;
- Schüler sehen ausschließlich ihre eigenen, für sie freigegebenen Vorgänge;
- für jeden externen Dienst vor Einsatz Rechtsgrundlage, Auftragsverarbeitung, Speicherort und Rechtekonzept mit Schulträger/Datenschutzbeauftragten prüfen.

Diese Recherche stellt keine Rechtsberatung dar. Dass Moodle bereits zugelassen ist, ist ein starkes praktisches Argument, ersetzt aber nicht die lokale Prüfung von Rollen, Logs und Aufbewahrung.

## Risiken und vor der Umsetzung zu prüfende Annahmen

1. Die Moodle-Installation hat Aktivitätsabschluss auf Website- und Kursebene aktiviert; beide Lehrkraftrollen besitzen `moodle/course:overridecompletion` und dürfen Kurslogs sehen.
2. Die verwendete Moodle-App bzw. mobile Webansicht erlaubt den Abschlussbericht in einer für den Unterricht schnellen Form. Moodle dokumentiert mobile Abschluss- und Aufgabenfunktionen, nicht aber diesen konkreten Mehrfachablauf.
3. Für Teilmengen sind Gruppenrestriktionen in der lokalen Moodle-Version für die gewählte leichte Aktivität verfügbar und auf iPhone ausreichend schnell einrichtbar.
4. Das Log genügt fachlich als **Abhakprotokoll**: Es hält den handelnden Nutzer, den betroffenen Schüler und die Aktion fest; eine besonders bequeme, unveränderbare Historienansicht pro Vorgang ist kein zugesichertes Kern-UI-Feature.
5. Der Webservice wird mit kleinster nötiger Funktionsmenge und pro Lehrkraft getrenntem Token eingerichtet. Erst im Testkurs prüfen, ob die lokale Moodle-Version den Override-Endpunkt im gewählten externen Dienst freigibt.

## Quellen

- Moodle: [Aktivitätsabschluss](https://docs.moodle.org/502/en/Activity_completion), [Aktivitätsabschlussbericht](https://docs.moodle.org/401/en/Activity_completion_report) und [Fähigkeit zum Überschreiben](https://docs.moodle.org/502/en/Capabilities/moodle/course%3Aoverridecompletion).
- Moodle: [Teilnehmerverwaltung](https://docs.moodle.org/en/Participants), [Kurslogs](https://docs.moodle.org/38/en/Logs) und das Kernereignis [`course_module_completion_updated`](https://github.com/moodle/moodle/blob/main/lib/classes/event/course_module_completion_updated.php).
- Moodle: [Webservice-Framework](https://docs.moodle.org/dev/Web_services) und [offizielle Funktionsliste](https://docs.moodle.org/dev/Web_service_API_functions) (u. a. Abschluss- und Aufgabenfunktionen).
- Moodle: [mobile Funktionen](https://docs.moodle.org/500/en/Moodle_app_features), [mobile Aufgaben](https://docs.moodle.org/502/en/Moodle_Mobile_assignment), [Offline-Aufgaben](https://docs.moodle.org/400/en/Using_Assignment) und [Filter für Nicht-Eingereichte](https://docs.moodle.org/400/en/Using_Assignment).
- Moodle: [Checklist im offiziellen Plugin-Verzeichnis](https://moodle.org/plugins/mod_checklist), [Schnellhilfe](https://docs.moodle.org/404/en/Checklist_quick_guide) und [ausführliche Checklist-Dokumentation](https://docs.moodle.org/405/en/Checklist_module). Der [aktuelle `mod_checklist`-Quellcode](https://github.com/davosmith/moodle-checklist) belegt [Rollenrechte](https://github.com/davosmith/moodle-checklist/blob/master/db/access.php), [mobile/externe Funktionen](https://github.com/davosmith/moodle-checklist/blob/master/db/services.php), [die auf den angemeldeten Nutzer begrenzte Statusfunktion](https://github.com/davosmith/moodle-checklist/blob/master/classes/external/update_item_state.php), [das Lehrkraft-Ereignis](https://github.com/davosmith/moodle-checklist/blob/master/classes/event/teacher_checks_updated.php), [gespeicherte Lehrkraft-/Zeit-Felder](https://github.com/davosmith/moodle-checklist/blob/master/db/install.xml) und [Gruppenfilter-Tests](https://github.com/davosmith/moodle-checklist/blob/master/tests/behat/groups.feature).
- Moodle: [Datenbankaktivität](https://docs.moodle.org/400/en/Database_activity_module) und [FAQ zur Sichtbarkeit eigener Einträge](https://docs.moodle.org/en/Database_FAQ).
- Apple: [API-Anfragen in Kurzbefehle](https://support.apple.com/en-euro/guide/shortcuts/apd58d46713f/ios).
- Datenschutz: [DSGVO, Art. 5](https://eur-lex.europa.eu/legal-content/DE/TXT/?uri=CELEX%3A32016R0679) und [DSK-Orientierungshilfe zu Online-Lernplattformen](https://www.bfdi.bund.de/SharedDocs/Downloads/DE/DSK/Orientierungshilfen/OH_OnlineLernplattformen.pdf?__blob=publicationFile&v=2).
- Alternative: [Nextcloud-Nutzer und Gruppen](https://docs.nextcloud.com/server/stable/admin_manual/configuration_user/user_configuration.html).
