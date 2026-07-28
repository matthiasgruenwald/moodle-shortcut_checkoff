# Machbarkeitsprüfung: Zwei-Spalten-Auswahlseite in Apple Kurzbefehlen

**Forschungsfrage:** Ist es technisch möglich, in einem Apple-Kurzbefehl eine Zwei-Spalten-Auswahlseite zu bauen, auf der die Lehrkraft pro Schüler auswählt: nur Vorgang A, nur Vorgang B, beide oder keiner?

**Ergebnis auf einen Blick:** **Nein** – Apple Kurzbefehle unterstützen keine mehrspaltige Auswahl-UI. Eine direkte Umsetzung der gewünschten Ansicht erfordert entweder einen Workaround innerhalb von Kurzbefehlen (mit Abstrichen bei der Usability) oder einen Plattformwechsel auf eine Web-App oder native App.

---

## 1. Technisches Fundament von MoKA

MoKA ist ein Apple-Kurzbefehl (`.shortcut`-Datei), der als plist-XML gespeichert wird. Die gesamte Benutzerinteraktion läuft über die eingebauten UI-Aktionen der Kurzbefehle-App. Es gibt keinen nativen Mechanismus, um eigene Views oder Layouts innerhalb eines Kurzbefehls einzubetten.

Quellen:
- `/home/user/moodle-shortcut_checkoff/README.md` (Zeile 1–5): „MoKA ist ein Apple-Kurzbefehl … der Kurzbefehl ist der praxistaugliche Bearbeitungsweg."
- `/home/user/moodle-shortcut_checkoff/CONTEXT.md` (Zeile 16): „Kursgebundener Kurzbefehl: Ein Apple-Kurzbefehl, der fest einem Moodle-Kurs zugeordnet ist … Lehrkräfte bearbeiten damit mehrere Vorgänge oder Schüler ohne die für die Moodle-Oberfläche unpraktischen Einzelschritte."
- `/home/user/moodle-shortcut_checkoff/docs/adr/0012-abhaklisten.md` (Zeile 3–8): Die XML-Datei `shortcuts/Abhaklisten.xml` verwendet `is.workflow.actions.*`-Aktionen; das aktuelle Design sieht sequentielle Auswahl vor: erst Vorgang, dann Schüler (oder umgekehrt).

---

## 2. Verfügbare UI-Aktionen in Apple Kurzbefehlen

Die folgende Liste ergibt sich aus der vollständigen Analyse der Aktionskenner in realen `.shortcut`-XML-Dateien (GitHub-Suche über öffentliche Repos, u.a. `BobRazowsky/shortcuts`, `jimbrig/ios-shortcuts`, `lzilioli/iOS-Util-Shortcuts`).

### Auswahl- und Menü-Aktionen

| Aktionskenner | Bezeichnung in der App | Beschreibung |
|---|---|---|
| `is.workflow.actions.choosefromlist` | Aus Liste auswählen | Einspaltige Liste; optionale Mehrfachauswahl (`WFChooseFromListActionSelectMultiple`); optionale Schaltfläche „Alle auswählen" (`WFChooseFromListActionSelectAll`) |
| `is.workflow.actions.choosefrommenu` | Menü | Verzweigung in der Ablaufsteuerung; jede Option ist ein Ast im Kurzbefehl; nur Einzelauswahl |
| `is.workflow.actions.ask` | Eingabe abfragen | Texteingabe, Zahl, Datum oder URL |
| `is.workflow.actions.alert` | Hinweis anzeigen | Modaler Dialog mit OK / Abbrechen |
| `is.workflow.actions.showresult` | Ergebnis anzeigen | Zeigt Text an, keine Rückgabe |

Quellen:
- GitHub-Codesuche nach `WFChooseFromListActionSelectMultiple WFWorkflowActionParameters language:xml` (15 Treffer, alle zeigen dieselben Parameter: `WFChooseFromListActionPrompt`, `WFChooseFromListActionSelectMultiple`, `WFChooseFromListActionSelectAll`)
- GitHub-Codesuche nach `WFChooseFromListActionSelectAll language:xml` (3 Treffer, Beispiele: `lzilioli/iOS-Util-Shortcuts/src/SC Pllr ⬇️.xml`, `jimbrig/ios-shortcuts/src/XML/Backup shortcuts.xml`)
- `BobRazowsky/shortcuts/app/data/allnodes.xml` (SHA `bc5cd92`, vollständige Knotenliste der Kurzbefehle-App): Enthält `choosefromlist` und `choosefrommenu`; kein Grid-, Tabellen- oder Mehrspalten-Aktionskenner vorhanden.
- Eigene Auswertung von `/home/user/moodle-shortcut_checkoff/shortcuts/Abhaklisten.xml` (grep auf `choosefromlist`, `WFMenuItems`): Bestätigt, dass MoKA ausschließlich `choosefromlist` (einspaltig) und `choosefrommenu` (Verzweigung) einsetzt.

### Web-Aktionen (potenzielle Umgehung)

| Aktionskenner | Bezeichnung in der App | Beschreibung |
|---|---|---|
| `is.workflow.actions.showwebpage` | Webseite anzeigen | Öffnet eine URL in einem In-App-WebView (read-only) |
| `is.workflow.actions.runjavascriptonwebpage` | JavaScript in Webseite ausführen | Führt JS in einem bereits geöffneten Safari-Tab aus; kann Werte zurückgeben |

**Einschränkung:** `showwebpage` öffnet Webseiten in einem modalen View. Aus diesem View lassen sich **keine Daten zurück in den laufenden Kurzbefehl übergeben**. Der Kurzbefehl wartet nicht auf Benutzereingaben im WebView und liest kein Ergebnis aus. Eine interaktive HTML-Seite, die eine Auswahl zurückgibt, ist mit dieser Aktion allein nicht realisierbar.

`runjavascriptonwebpage` setzt voraus, dass Safari mit einer bestimmten Seite geöffnet ist; es erzeugt keine eigene UI und kann kein benutzerdefiniertes HTML rendern.

---

## 3. Warum eine Zwei-Spalten-Ansicht nicht möglich ist

Die `choosefromlist`-Aktion ist die einzige interaktive Auswahl-UI in Kurzbefehlen. Ihre Darstellung ist ausschließlich eine einspaltige, scrollbare Liste mit optionalen Häkchen für Mehrfachauswahl. Die XML-Schnittstelle kennt keine Parameter für:

- Spaltenanzahl oder Gitterlayout
- Zeilenstruktur mit mehreren auswählbaren Feldern pro Zeile
- Gleichzeitige Auswahl zweier unabhängiger Mengen in einer Ansicht

Eine Ansicht der Form

```
Schüler         Vorgang A   Vorgang B
Max Mustermann  [x]         [ ]
Lena Fischer    [ ]         [x]
Tim Bauer       [x]         [x]
```

lässt sich mit den vorhandenen Kurzbefehle-Aktionen **nicht** rendern.

---

## 4. Workarounds innerhalb von Kurzbefehlen

Falls der Kurzbefehlsrahmen beibehalten werden soll, gibt es drei abgestufte Annäherungen. Alle haben Usability-Nachteile gegenüber einer echten Zwei-Spalten-Ansicht.

### 4a. Sequentielle Auswahl (zwei getrennte Dialoge)

Der Kurzbefehl zeigt nacheinander zwei `choosefromlist`-Dialoge:
1. „Welche Schüler sollen Vorgang A erhalten?" → Mehrfachauswahl
2. „Welche Schüler sollen Vorgang B erhalten?" → Mehrfachauswahl (aus denselben Schülern)

**Vorteil:** Einfach umzusetzen; Schüler können jeweils in mehreren Dialogen ausgewählt werden (beide Vorgänge) oder in keinem (keiner).  
**Nachteil:** Kein direkter Überblick pro Schüler; die Lehrkraft muss die Belegung zweier Listen im Kopf behalten; kein visuelles Gegenüberstellen.

**Umsetzungsaufwand in MoKA:** Niedrig. Der bestehende Ablauf müsste um einen zweiten Vorgang-Auswahl-Schritt ergänzt werden (zweite `choosefromlist`-Instanz mit denselben Schülern).

### 4b. Kodierte Kombinationseinträge (eine Liste, vier Optionen)

Für jeden Schüler werden vier Einträge in der Liste erzeugt:

```
Max Mustermann – nur A
Max Mustermann – nur B
Max Mustermann – A und B
(kein Eintrag für „keiner" nötig: Schüler einfach nicht auswählen)
```

Die Lehrkraft wählt pro Schüler genau einen Eintrag aus. Anschließend wertet der Kurzbefehl die Auswahl per Text-Erkennung aus.

**Vorteil:** Ein einziger Dialog.  
**Nachteil:** Bei 30 Schülern enthält die Liste 90–120 Einträge; extrem unübersichtlich; fehleranfällig (Lehrkraft könnte mehrere Optionen desselben Schülers auswählen).

### 4c. Schleife mit einzelnem Schülerdialog

Für jeden Schüler wird ein kleines Menü angezeigt: „Vorgang A / Vorgang B / Beide / Keiner". Das geschieht in einer Zählschleife über alle Schüler.

**Vorteil:** Klare Darstellung pro Schüler.  
**Nachteil:** Bei 30 Schülern werden 30 aufeinanderfolgende Dialoge angezeigt; nicht praxistauglich für den schnellen Einsatz im Unterricht. Verstößt gegen das Ziel „zügig" aus `CONTEXT.md` Zeile 17 und 29.

---

## 5. Alternativen außerhalb von Apple Kurzbefehlen

Falls die Zwei-Spalten-Ansicht eine harte Anforderung ist, muss das Fundament gewechselt werden. Die drei realistischen Optionen:

### 5a. Progressive Web App (PWA)

Eine PWA läuft im Browser und kann mit HTML/CSS eine beliebige tabellarische UI darstellen, einschließlich Checkboxen pro Zeile und Spalte. Sie kommuniziert über die vorhandenen Moodle-Webservice-Endpunkte (dieselben wie MoKA). Installation als Icon auf dem Homescreen über Safari „Zum Home-Bildschirm hinzufügen".

**Vorteile:** Plattformübergreifend (iPhone, iPad, Mac); kein App-Store-Prozess; dieselbe Moodle-REST-API wie im Kurzbefehl nutzbar.  
**Nachteile:** Kein Zugriff auf iOS-System-Features (z.B. Benachrichtigungen ohne Safari Push); erfordert Webentwicklung; Offline-Fähigkeit eingeschränkt; kein nativer Look-and-Feel.

**Technische Einschätzung:** Direkt umsetzbar mit den bereits aktivierten Moodle-Webservice-Funktionen (`core_enrol_get_enrolled_users`, `core_completion_override_activity_completion_status` etc., vgl. `README.md` Zeile 34–42).

### 5b. Native iOS-App (SwiftUI / UIKit)

Eine native App bietet volle UI-Kontrolle: `List`- oder `LazyVGrid`-Views mit `Toggle`-Elementen pro Zeile und Spalte sind in SwiftUI direkt möglich.

**Vorteile:** Native Performance; voller iOS-Feature-Zugang; bestes Nutzererlebnis.  
**Nachteile:** Entwicklungsaufwand erheblich höher als PWA; Apple Developer Program erforderlich (99 $/Jahr); App-Store-Review oder Ad-hoc-Verteilung für andere Lehrkräfte kompliziert.

### 5c. Scriptable (Drittanbieter-Scripting-App)

[Scriptable](https://scriptable.app) ist eine iOS-App, die JavaScript-Skripte mit Zugriff auf iOS-APIs ausführt. Sie unterstützt benutzerdefinierte UI-Dialoge (`UITable`, `Alert`) und kann über URL-Schemes Daten an Kurzbefehle zurückgeben.

**Vorteile:** Scriptable-Skripte können eine Tabellen-UI mit Zeilen und mehreren auswählbaren Elementen zeigen; Daten können per `x-callback-url` an den aufrufenden Kurzbefehl zurückgegeben werden; kein App-Store-Prozess für das Skript selbst.  
**Nachteile:** Erfordert zusätzliche App-Installation; `UITable` in Scriptable ist einspaltig (Zeilen mit Titel und Untertitel); für eine echte Zwei-Spalten-Checkbox-Ansicht müsste auf `WebView` innerhalb von Scriptable ausgewichen werden, was wiederum HTML/JS erfordert. Die URL-Callback-Architektur erhöht die Komplexität.

---

## 6. Zusammenfassung und Empfehlung

| Option | Zwei-Spalten-UI | Aufwand | Plattform bleibt |
|---|---|---|---|
| choosefromlist sequentiell (4a) | Nein (2 getrennte Dialoge) | Niedrig | Ja (Kurzbefehl) |
| Kodierte Kombinationen (4b) | Annähernd (1 Dialog, unübersichtlich) | Mittel | Ja (Kurzbefehl) |
| Schülerschleife (4c) | Nein (30+ Dialoge) | Mittel | Ja (Kurzbefehl) |
| Progressive Web App | Ja | Mittel | Nein (Browser) |
| Native iOS-App | Ja | Hoch | Nein (App) |
| Scriptable + Callback | Eingeschränkt | Mittel–Hoch | Teilweise |

**Empfehlung:** Wenn die Zwei-Vorgänge-parallele Ansicht selten benötigt wird (z.B. nur bei der Einrichtung), ist der sequentielle Workaround (4a) der geringste Aufwand. Wenn sie ein regelmäßiges Szenario ist, ist eine **Progressive Web App** der pragmatischste Weg: Die Moodle-Webservice-Infrastruktur ist bereits vorhanden und muss nicht geändert werden; nur die UI-Schicht wechselt den Träger.

Die Entscheidung über einen Plattformwechsel betrifft den Kern des Projekts (vgl. `CONTEXT.md` Zeile 25: „falls sie sich nicht sinnvoll mit den übrigen Kernabläufen verbinden lässt, wird die Plattformentscheidung erneut geprüft") und sollte als eigener ADR-Prozess geführt werden.

---

*Recherchiert am 2026-07-28. Primärquellen: Quellcode in diesem Repository, öffentliche Shortcut-XML-Dateien auf GitHub (BobRazowsky/shortcuts SHA bc5cd92, jimbrig/ios-shortcuts, lzilioli/iOS-Util-Shortcuts, wrboyce/ios-shortcuts). Apple-Support-Seiten (support.apple.com/guide/shortcuts) und Apple-Developer-Docs (developer.apple.com/documentation/shortcuts) waren zum Recherchezeitpunkt nicht per HTTP erreichbar (403/404); die Analyse basiert daher auf dem plist-XML-Format realer `.shortcut`-Dateien und der vollständigen Aktionskennerliste aus `allnodes.xml`.*
