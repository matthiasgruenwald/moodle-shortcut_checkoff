# MoKA – Moodle-Kurzbefehl für Abhaklisten

*English name: MoSCo – Moodle Shortcut Check-off*

MoKA ist ein Apple-Kurzbefehl, mit dem Lehrkräfte schulische Vorgänge in einem Moodle-Kurs für einzelne oder mehrere Schüler zügig abhaken. Ein Vorgang ist eine Moodle-Aufgabe mit Aktivitätsabschluss. Moodle bleibt die Quelle für den aktuellen Status, die Berechtigungen und das Abhakprotokoll; der Kurzbefehl ist der praxistaugliche Bearbeitungsweg auf iPhone, iPad und Mac.

![Übersicht über das Abhaklisten-System](docs/diagrams/abhaklisten-uebersicht.png)

Die Ablaufübersicht mit Erläuterungen steht als [PDF](docs/diagrams/abhaklisten-uebersicht.pdf) bereit. GitHub zeigt PDFs nicht innerhalb der README an, öffnet sie aber über diesen Link.

## Version und Lizenz

Die aktuelle veröffentlichte Version ist **0.1.2** (22. Juli 2026). Sie umfasst immer gemeinsam die Moodle-Kursvorlage, den Apple-Kurzbefehl und diese Dokumentation. Änderungen und Erweiterungen sind im [Versionsverlauf](CHANGELOG.md) festgehalten.

Das Projekt steht unter der [GNU Affero General Public License v3.0](LICENSE) (AGPL-3.0-only). Wer eine veränderte Version für andere über ein Netzwerk bereitstellt, muss deren vollständigen Quelltext unter derselben Lizenz zugänglich machen.

## Einrichtung in der richtigen Reihenfolge

1. Der Moodle-Admin richtet den eingeschränkten Webservice für Abhaklisten ein und stellt die benötigten Zusatzblöcke bereit.
2. Die Lehrkraft importiert die [Moodle-Kursvorlage](templates/moodle/Abhaklisten-Vorlage.mbz), benennt den Kurs sinnvoll und schreibt die Schüler ein.
3. Die Lehrkraft installiert den Apple-Kurzbefehl, trägt Moodle-Basis und Kurs-ID ein und richtet ihren persönlichen Moodle-Token ein.
4. Danach kann der erste Vorgang angelegt und für Schüler abgehakt werden.

Jeder Kurzbefehl ist genau einem Moodle-Kurs zugeordnet. Für jeden weiteren Kurs wird eine eigene Kopie des Kurzbefehls eingerichtet und mit dessen Moodle-Basis und Kurs-ID konfiguriert. Die Schüler stammen aus der Kurseinschreibung; Namen oder Listen werden nicht zusätzlich gepflegt.

## Einmalige Einrichtung durch die Moodle-Administration

Der Moodle-Admin aktiviert Webservices und das REST-Protokoll und legt einen eigenen externen Dienst für Abhaklisten an. Der Dienst wird nur für die vorgesehenen Lehrkraftkonten beziehungsweise eine passend eingeschränkte Rolle freigegeben.

Der Dienst enthält ausschließlich diese Funktionen:

| Funktion | Zweck im Abhaklisten-System |
| --- | --- |
| `core_course_get_contents` | sichtbare Kursabschnitte und Aufgaben lesen |
| `core_enrol_get_enrolled_users` | eingeschriebene Schüler laden |
| `core_courseformat_get_state` | Vorlage und hervorgehobenen Zielabschnitt bestimmen |
| `core_courseformat_update_course` | Vorlage kopieren und neue Aufgabe sichtbar schalten |
| `core_update_inplace_editable` | kopierte Aufgabe umbenennen |
| `core_completion_get_activities_completion_status` | Abschlussstatus lesen |
| `core_completion_override_activity_completion_status` | Abschluss für einen Schüler setzen oder entfernen |

Die vollständige technische Referenz steht in [docs/agents/moodle-webservices.md](docs/agents/moodle-webservices.md).

Für die Kursvorlage sollten außerdem die Moodle-Blöcke **Fortschrittsbalken** (`completion_progress`, englisch: Completion Progress) und **Stapelverarbeitung** (`massaction`, englisch: Mass Actions) installiert sein. Der Fortschrittsbalken zeigt den Abschlussfortschritt im Kurs; die Stapelverarbeitung erleichtert Lehrkräften die Bearbeitung mehrerer Kursinhalte. Die Blöcke sind für die technische Funktion des Kurzbefehls nicht erforderlich, gehören aber zur vorgesehenen Handhabung der Kursvorlage.

## Moodle-Kurs importieren und vorbereiten

Die Lehrkraft importiert die [Kursvorlage](templates/moodle/Abhaklisten-Vorlage.mbz) über die Moodle-Funktion zum Wiederherstellen eines Kurses. Anschließend vergibt sie einen eindeutigen Kursnamen und Kurznamen, schreibt die beteiligten Schüler und Lehrkräfte ein und prüft, dass der Aktivitätsabschluss im Kurs aktiviert ist.

Im Kurs werden Vorgänge als Aktivitäten vom Typ **Aufgabe** geführt. Für jeden Vorgang muss der Aktivitätsabschluss aktiviert und für Lehrkräfte überschreibbar sein. Sichtbare Aufgaben erscheinen im Kurzbefehl als auswählbare Vorgänge.

Die Vorlage enthält außerdem eine versteckte Aufgaben-Aktivität mit dem Namen **Vorlage**. Sie enthält die Grundeinstellungen für neue Vorgänge, bleibt für Schüler verborgen und wird nicht in den Auswahllisten angeboten. Beim Anlegen eines neuen Vorgangs kopiert der Kurzbefehl diese Vorlage in den hervorgehobenen Kursabschnitt, vergibt den eingegebenen Titel und schaltet die Kopie sichtbar.

Der in Moodle hervorgehobene Kursabschnitt legt fest, in welchem Thema der Kurzbefehl neue Vorgänge anlegt. Vor der Nutzung von **Neuer Vorgang** muss die Lehrkraft deshalb den gewünschten Abschnitt in Moodle hervorheben.

Die Vorlage einschließlich ihres Namens und aller Einstellungen darf nicht verändert, sichtbar geschaltet oder gelöscht werden. Sie verbindet „Abschluss durch Abgabe“ mit deaktivierten Abgabemöglichkeiten. Dadurch können Schüler den Abschluss nicht selbst auslösen; nur Lehrkräfte setzen oder entfernen ihn über den Kurzbefehl. Änderungen an der Vorlage würden nur künftig erzeugte Vorgänge betreffen und können diesen Ablauf beschädigen.

Die Kurs-ID wird später für den Kurzbefehl benötigt. Sie steht in der Kursadresse hinter `id=`, etwa in `…/course/view.php?id=18`.

## Kurzbefehl einrichten

Die Datei [shortcuts/output/MoKA.shortcut](shortcuts/output/MoKA.shortcut) auf iPhone, iPad oder Mac öffnen. Die App **Kurzbefehle** öffnet sich; dort den Import bestätigen und anschließend den Kurzbefehl in der Bearbeitungsansicht öffnen. Dort werden die zwei Pflichtfelder eingetragen:

1. **Moodle-Basis:** nur der Hostname, zum Beispiel `moodle.example.de`, ohne `https://` und ohne weiteren Pfad.
2. **Kurs-ID:** die numerische ID des vorbereiteten Moodle-Kurses.

Der **Debugmodus** ist optional: Im Alltag bleibt er auf `0`; mit `1` zeigt der Kurzbefehl zusätzliche Benachrichtigungen zur Fehlersuche.

Der Kurzbefehl funktioniert auf iPhone, iPad und Mac. Alle Varianten arbeiten über Moodle mit demselben Kurs.

Beim ersten Start fordert der Kurzbefehl den persönlichen Moodle-Token an und öffnet dafür die Schlüssel-Seite von Moodle. Er speichert den Token lokal in `.env.moka.txt`; die Vorlage selbst enthält keinen Token. Erkennt Moodle einen ungültigen gespeicherten Token, startet der Kurzbefehl die persönliche Einrichtung erneut.

Der persönliche Token ist für die freigegebenen Webservice-Funktionen so vertraulich wie Benutzername und Passwort. Wer ihn besitzt, kann diese Funktionen mit den Rechten der zugehörigen Lehrkraft ausführen. Den Token deshalb niemals weitergeben. Bei Verlust oder einem Verdacht auf Weitergabe in Moodle einen neuen persönlichen Schlüssel erzeugen; dadurch wird der bisherige Token ungültig.

## Mit dem Kurzbefehl arbeiten

Das Startmenü bietet vier Wege: **Vorgänge**, **Schüler**, **Neuer Vorgang** und **Vorgänge aufräumen**.

Über **Vorgänge** wird zuerst eine sichtbare Aufgabe gewählt. Danach zeigt der Kurzbefehl die offenen Schüler als Mehrfachauswahl. Die ausgewählten Schüler werden unmittelbar als erledigt markiert. Anschließend kann die vollständige Liste kontrolliert werden; bereits erledigte Einträge lassen sich nach Bestätigung wieder öffnen.

Über **Schüler** wird zuerst ein Schüler gewählt. Danach lassen sich dessen offene oder alle Vorgänge anzeigen und mehrere davon bearbeiten. Der Ablauf entspricht der Vorgangsansicht: Neue Abschlüsse werden sofort gesetzt, Entfernungen werden vorher bestätigt.

Über **Neuer Vorgang** wird ein Titel eingegeben. Der Kurzbefehl kopiert die versteckte Vorlage in den hervorgehobenen Kursabschnitt, setzt den Titel, schaltet die neue Aufgabe sichtbar und öffnet anschließend direkt die Schülerauswahl zum Abhaken.

Über **Vorgänge aufräumen** → **Manuell aufräumen** lassen sich mehrere aktuell sichtbare Vorgänge mit `👁` lokal ausblenden. Direkt danach zeigt die Kontrolle alle ausgeblendeten Vorgänge mit `🚫`; ausgewählte Einträge werden ohne weitere Rückfrage wieder eingeblendet. Der Filter speichert nur Vorgangs-IDs in einer nach Kurs-ID benannten lokalen Datei der jeweiligen Kurzbefehls-Kopie. Die Anzeige in Moodle bleibt für Schüler und Lehrkräfte unverändert; im Kurzbefehl bleiben lokal ausgeblendete Vorgänge über **Schüler** weiterhin für nachträgliche Korrekturen erreichbar.

Offene Einträge sind mit `🟥`, erledigte Einträge mit `🟩` gekennzeichnet. Nach Änderungen zeigt eine Zusammenfassung, welche Abschlüsse gesetzt oder entfernt wurden.

## Ablauf im Kurzbefehl

Die folgenden Ansichten zeigen einen beispielhaften Ablauf.

### Startmenü

![Startmenü des Kurzbefehls](docs/screenshots/startbildschirm.jpg)

### Neuer Vorgang

![Zusammenfassung nach dem Anlegen eines Vorgangs](docs/screenshots/anlegen-zusammenfassung.jpg)

### Vorgang: offene Schüler

![Offene Schüler für einen Vorgang abhaken](docs/screenshots/vorgang-offene.jpg)

### Vorgang: erledigte Schüler

![Erledigte Schüler eines Vorgangs prüfen oder entfernen](docs/screenshots/vorgang-erledigte.jpg)

### Vorgangs-Zusammenfassung

![Zusammenfassung der Änderungen an einem Vorgang](docs/screenshots/vorgang-zusammenfassung.jpg)

### Schüler: offene Vorgänge

![Offene Vorgänge eines Schülers abhaken](docs/screenshots/schueler-offene.jpg)

### Schüler-Zusammenfassung

![Zusammenfassung der Änderungen für einen Schüler](docs/screenshots/schueler-zusammenfassung.jpg)

## Fehlerbehebung

| Beobachtung | Zuerst prüfen |
| --- | --- |
| Kurs oder Vorgänge werden nicht geladen | Moodle-Basis, Kurs-ID und persönlichen Token prüfen |
| Token ist ungültig | persönlichen Token in Moodle zurücksetzen und den Kurzbefehl erneut starten |
| Ein Vorgang erscheint nicht | Aktivitätstyp **Aufgabe**, Sichtbarkeit und Aktivitätsabschluss prüfen |
| Schüler fehlen | Kurseinschreibung und Moodle-Rolle `student` prüfen |
| Neuer Vorgang wird nicht erzeugt | versteckte Aufgabe **Vorlage**, hervorgehobenen Zielabschnitt und Lehrkraftrechte prüfen |
| Fehler ist nicht nachvollziehbar | Debugmodus vorübergehend auf `1` setzen, den Ablauf wiederholen und die angezeigten Benachrichtigungen zusammen mit den Arbeitsschritten in einem Issue oder einer Anfrage an eine KI weitergeben; Tokens und Schülerdaten dabei nicht mitschicken |

## Moodle-Kursansichten

Die Schüleransicht zeigt sichtbare Vorgänge und ihren Abschlussstatus.

![Moodle-Kursansicht für Schüler](docs/screenshots/Moodle-Schueleransicht.png)

In der Lehrkraftansicht bleiben die Aufgaben-Vorlage und der hervorgehobene Zielabschnitt sichtbar; neue Vorgänge werden in diesem Abschnitt angelegt.

![Moodle-Kursansicht für Lehrkräfte in der Bearbeitung](docs/screenshots/Moodle-Lehrkraefteansicht-Bearbeitung.png)

## Weiterentwicklung

Die Weiterentwicklung erfolgt mit Codex und dem Skill **Shortcuts Playground**. Dieser Skill ist erforderlich, weil er die XML-Struktur des Kurzbefehls prüft, den signierten `.shortcut` erzeugt und die Roh-XML archiviert. Die **Karpathy Guidelines** sind empfohlen: Sie halten Änderungen klein, machen Annahmen sichtbar und verlangen eine überprüfbare Erfolgskontrolle.

Der Generator [shortcuts/build_abhaklisten_shortcut.py](shortcuts/build_abhaklisten_shortcut.py) ist die Quelle für [shortcuts/Abhaklisten.xml](shortcuts/Abhaklisten.xml). Nach jeder Änderung wird zuerst die XML-Datei neu erzeugt und anschließend der vereinbarte Ablauf geprüft:

```sh
python3 shortcuts/build_abhaklisten_shortcut.py
python3 shortcuts/test_abhaklisten_contract.py
```

Danach wird die XML-Datei mit den Skripten des installierten Shortcuts-Playground-Skills validiert und signiert. `SKILL_DIR` steht dabei für dessen Installationsordner:

```sh
python3 "$SKILL_DIR/scripts/validate_shortcut.py" shortcuts/Abhaklisten.xml
"$SKILL_DIR/scripts/sign_shortcut.sh" shortcuts/Abhaklisten.xml --name MoKA
```

Vor einem Commit muss die signierte Datei vorhanden und größer als null Byte sein. Änderungen an der Shortcut-Logik, der XML-Datei, dem Generator und dem Vertragstest gehören stets zusammen.
