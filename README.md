# Abhaklisten für Moodle

Mit dem Abhaklisten-System verwalten Lehrkräfte schulische Vorgänge für einzelne oder mehrere Schüler direkt in einem Moodle-Kurs. Ein Vorgang ist eine Moodle-Aufgabe mit Aktivitätsabschluss. Moodle bleibt die Quelle für den aktuellen Status und das Abhakprotokoll; der Apple-Kurzbefehl macht die Bearbeitung auf iPhone oder iPad schnell zugänglich.

![Übersicht über das Abhaklisten-System](docs/diagrams/abhaklisten-uebersicht.png)

Die Ablaufübersicht mit Erläuterungen steht als [PDF](docs/diagrams/abhaklisten-uebersicht.pdf) bereit. GitHub zeigt PDFs nicht innerhalb der README an, öffnet sie aber über diesen Link.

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

Weitere Funktionen sollen nicht hinzugefügt werden. Insbesondere benötigt der Kurzbefehl keine Gruppenverwaltung, keinen Kurswähler und keine allgemeine Kursbearbeitung. Die vollständige technische Referenz steht in [docs/agents/moodle-webservices.md](docs/agents/moodle-webservices.md).

Für die Kursvorlage sollten außerdem die Moodle-Blöcke **Completion Progress** und **Mass Actions** installiert sein. `Completion Progress` zeigt den Abschlussfortschritt im Kurs; `Mass Actions` erleichtert Lehrkräften die Stapelbearbeitung von Kursinhalten. Die Blöcke sind für die technische Funktion des Kurzbefehls nicht erforderlich, gehören aber zur vorgesehenen Handhabung der Kursvorlage.

## Moodle-Kurs importieren und vorbereiten

Die Lehrkraft importiert die [Kursvorlage](templates/moodle/Abhaklisten-Vorlage.mbz) über die Moodle-Funktion zum Wiederherstellen eines Kurses. Anschließend vergibt sie einen eindeutigen Kursnamen und Kurznamen, schreibt die beteiligten Schüler und Lehrkräfte ein und prüft, dass der Aktivitätsabschluss im Kurs aktiviert ist.

Im Kurs werden Vorgänge als Aktivitäten vom Typ **Aufgabe** geführt. Für jeden Vorgang muss der Aktivitätsabschluss aktiviert und für Lehrkräfte überschreibbar sein. Sichtbare Aufgaben erscheinen im Kurzbefehl als auswählbare Vorgänge.

Die Vorlage enthält außerdem eine versteckte Aufgaben-Aktivität mit dem Namen **Vorlage**. Sie enthält die Grundeinstellungen für neue Vorgänge, bleibt für Schüler verborgen und wird nicht in den Auswahllisten angeboten. Beim Anlegen eines neuen Vorgangs kopiert der Kurzbefehl diese Vorlage in den hervorgehobenen Kursabschnitt, vergibt den eingegebenen Titel und schaltet die Kopie sichtbar.

Die Vorlage darf deshalb nicht gelöscht, sichtbar geschaltet oder in eine andere Aktivitätsart umgewandelt werden. Änderungen an ihren Grundeinstellungen gelten für künftig erzeugte Vorgänge; bereits angelegte Vorgänge bleiben davon unberührt.

Die Kurs-ID wird später für den Kurzbefehl benötigt. Sie steht in der Kursadresse hinter `id=`, etwa in `…/course/view.php?id=18`.

## Kurzbefehl einrichten

Die teilbare Datei ist [shortcuts/output/Abhaklisten.shortcut](shortcuts/output/Abhaklisten.shortcut). Nach dem Import werden am Anfang des Kurzbefehls drei sichtbare Felder eingetragen:

1. **Moodle-Basis:** nur der Hostname, zum Beispiel `moodle.example.de`, ohne `https://` und ohne weiteren Pfad.
2. **Kurs-ID:** die numerische ID des vorbereiteten Moodle-Kurses.
3. **Debugmodus:** im Alltag `0`; mit `1` zeigt der Kurzbefehl zusätzliche Benachrichtigungen zur Fehlersuche.

Beim ersten Start fordert der Kurzbefehl den persönlichen Moodle-Token an und öffnet dafür die Schlüssel-Seite von Moodle. Er speichert den Token lokal in `.env.abhaklisten.txt`; die teilbare Vorlage selbst enthält keinen Token. Erkennt Moodle einen ungültigen gespeicherten Token, startet der Kurzbefehl die persönliche Einrichtung erneut.

Tokens sind Zugangsdaten: Sie dürfen weder weitergegeben noch in eine geteilte Kurzbefehl-Datei, Dokumentation oder ein Git-Repository geschrieben werden.

## Mit dem Kurzbefehl arbeiten

Das Startmenü bietet drei Wege: **Vorgänge**, **Schüler** und **Neuer Vorgang**.

Über **Vorgänge** wird zuerst eine sichtbare Aufgabe gewählt. Danach zeigt der Kurzbefehl die offenen Schüler als Mehrfachauswahl. Die ausgewählten Schüler werden unmittelbar als erledigt markiert. Anschließend kann die vollständige Liste kontrolliert werden; bereits erledigte Einträge lassen sich nach Bestätigung wieder öffnen.

Über **Schüler** wird zuerst ein Schüler gewählt. Danach lassen sich dessen offene oder alle Vorgänge anzeigen und mehrere davon bearbeiten. Der Ablauf entspricht der Vorgangsansicht: Neue Abschlüsse werden sofort gesetzt, Entfernungen werden vorher bestätigt.

Über **Neuer Vorgang** wird ein Titel eingegeben. Der Kurzbefehl kopiert die versteckte Vorlage, setzt den Titel, schaltet die neue Aufgabe sichtbar und öffnet anschließend direkt die Schülerauswahl zum Abhaken.

Offene Einträge sind mit `🟥`, erledigte Einträge mit `🟩` gekennzeichnet. Nach Änderungen zeigt eine Zusammenfassung, welche Abschlüsse gesetzt oder entfernt wurden.

## Hinweise für den Betrieb

Die aktuelle Version arbeitet jeweils kursweit: Sie wertet keine Gruppen oder Teilmengen aus und enthält kein Stundenraster. Fälligkeiten werden nicht über den Kurzbefehl gesetzt. Für solche Erweiterungen wäre ein zusätzlicher, gezielt berechtigter Moodle-Webservice nötig.

Bei einem Netzwerk- oder Moodle-Fehler können bereits zuvor ausgeführte Änderungen gespeichert sein. Es gibt keinen Gesamt-Rollback; nach einem Fehler sollte der Status im Moodle-Kurs oder durch einen erneuten Start des Kurzbefehls kontrolliert werden.

## Fehlerbehebung

| Beobachtung | Zuerst prüfen |
| --- | --- |
| Kurs oder Vorgänge werden nicht geladen | Moodle-Basis, Kurs-ID und persönlichen Token prüfen |
| Token ist ungültig | persönlichen Token in Moodle zurücksetzen und den Kurzbefehl erneut starten |
| Ein Vorgang erscheint nicht | Aktivitätstyp **Aufgabe**, Sichtbarkeit und Aktivitätsabschluss prüfen |
| Schüler fehlen | Kurseinschreibung und Moodle-Rolle `student` prüfen |
| Neuer Vorgang wird nicht erzeugt | versteckte Aufgabe **Vorlage**, hervorgehobenen Zielabschnitt und Lehrkraftrechte prüfen |
| Fehler ist nicht nachvollziehbar | Debugmodus vorübergehend auf `1` setzen |

## Technischer Stand

Der aktuelle Kurzbefehl wird durch `shortcuts/test_abhaklisten_contract.py` gegen seinen vereinbarten Ablauf geprüft. Die Architekturentscheidung und die Entwicklerdokumentation werden separat gepflegt; diese README ist die Anleitung für Administration und Anwendung.
