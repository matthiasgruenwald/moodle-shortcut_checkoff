# Moodle 5.1: Stundenraster für den kursgebundenen Kurzbefehl

Stand: 19. Juli 2026. Diese Notiz beantwortet, wo ein von Lehrkräften gepflegtes
Stundenraster pro Kurs liegen kann, damit ein kursgebundener Apple-Kurzbefehl einen
optionalen Abgabetermin in eine konkrete Uhrzeit übersetzt.

## Entscheidung

Pro Kurs wird eine **Moodle-Page** mit dem festen Namen `Kurzbefehl: Stundenraster`
angelegt und für Schüler verborgen. Ihr Inhalt ist die alleinige Quelle des
Kurzbefehl-Rasters. Die Lehrkraft aktualisiert den kurzen Text im normalen
Moodle-Editor; der Kurzbefehl liest ihn mit
`mod_page_get_pages_by_courses(courseids[0]=<courseid>)` und verwendet nur die Page
mit diesem Namen.

Eine Page ist dem Text-/Medienbereich vorzuziehen: Sie hat einen eigenen,
wohldefinierten Inhaltswert (`content`) und einen speziell dafür registrierten,
lesenden Webservice. Der Text-/Medienbereich liefert zwar ebenfalls die Einführung
eines Moduls, liegt aber sichtbar im Kursfluss und ist als Konfigurationsspeicher
weniger eindeutig. Die Kursbeschreibung scheidet aus, weil sie in Kurslisten und
gegebenenfalls außerhalb des Kurses sichtbar ist.

## Vorgabe für den Inhalt

Der Inhalt wird als reiner Text gepflegt, eine Zeile pro Zuordnung:

```text
1. Stunde = 08:00
2. Stunde = 08:55
3. Stunde = 10:05
4. Stunde = 11:00
```

Der Kurzbefehl entfernt HTML-Tags und geschützte Leerzeichen, akzeptiert Zeilen nach
`^([1-9][0-9]*)\\.\\s*Stunde\\s*=\\s*([01][0-9]|2[0-3]):[0-5][0-9]$` und bricht mit
einer klaren Fehlermeldung ab, wenn die gewählte Stunde nicht genau einmal vorkommt.
Das ist absichtlich strenger als eine stillschweigende Schätzung einer Uhrzeit.

## Einrichten und Rechte

1. Lehrkraft legt die Page im Pilotkurs an, trägt das Raster ein und wählt in den
   gemeinsamen Moduleinstellungen **„Vor Schülern verbergen“**. Sie muss die Page
   später nur über deren Einstellungen bearbeiten.
2. Der technische Dienst enthält `mod_page_get_pages_by_courses` zusätzlich zu den
   bereits freigegebenen Lesefunktionen. Das Moodle-Token gehört zu einer Lehrkraft
   und braucht im Modulkontext `mod/page:view`; zur Pflege benötigt die Lehrkraft die
   üblichen Kursbearbeitungsrechte.
3. Der Live-Test prüft mit einem Lehrkraft-Token, dass der Dienst genau eine Page mit
   `name`, `coursemodule`, `content` und `timemodified` zurückgibt. Ein Schüler-Token
   darf sie nicht lesen bzw. nicht in der Kurssicht erhalten.

Das versteckte Modul schützt die Daten vor Schülern, ersetzt aber nicht die
Token-Sicherheit: Das Lehrkraft-Token verbleibt ausschließlich auf dem verwalteten
Gerät und darf nicht in den Kurzbefehl-Export gelangen.

## Vergleich der Optionen

| Ort | Lesbarkeit für den Kurzbefehl | Sichtbarkeit / Pflege | Ergebnis |
| --- | --- | --- | --- |
| Kursbeschreibung | Kursobjekte können die Zusammenfassung liefern, aber kein speziell dafür zugesicherter Dienst | erscheint in Kurslisten; Recht `moodle/course:changesummary` | Nicht verwenden |
| Text-/Medienbereich | `mod_label_get_labels_by_courses` liefert die Einführung | inline im Kurs; ohne feste Kennung leicht versehentlich verändert | Nur Ausweichoption |
| Verborgene Page | `mod_page_get_pages_by_courses` liefert `content` und Modulmetadaten | normaler Editor, für Schüler verborgen | **Verwenden** |

## Quellen

- Moodle beschreibt die [Kursbeschreibung](https://docs.moodle.org/500/en/Course_settings)
  als Bestandteil von Kurslisten und nennt `moodle/course:changesummary` als
  Pflegeberechtigung.
- Die Moodle-Dokumentation zu [Page-Ressourcen](https://docs.moodle.org/501/en/Page_resource)
  beschreibt die lehrkraftgepflegte Textseite; die [gemeinsamen
  Moduleinstellungen](https://docs.moodle.org/404/en/Common_module_settings) erlauben
  das Verbergen vor Schülern.
- Im Moodle-5.1-Core registriert
  [`mod_page_get_pages_by_courses`](https://github.com/moodle/moodle/blob/MOODLE_501_STABLE/public/mod/page/db/services.php)
  einen lesenden Dienst mit `mod/page:view`; seine
  [Implementierung](https://github.com/moodle/moodle/blob/MOODLE_501_STABLE/public/mod/page/classes/external.php)
  gibt den Page-Inhalt zurück.
- Zum Vergleich: Der
  [`mod_label`-Dienst](https://github.com/moodle/moodle/blob/MOODLE_501_STABLE/public/mod/label/classes/external.php)
  liefert nur die Standard-Modulwerte einschließlich Einführung.
