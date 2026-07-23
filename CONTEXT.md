# MoKA

## Glossar

- **Abhaklisten-System**: Das gemeinsame digitale System, mit dem Lehrkräfte offene und erledigte schulbezogene Vorgänge je Schüler verwalten.
- **MoKA**: Der Produktname für den Moodle-Kurzbefehl für Abhaklisten. MoKA ist der zentrale Bearbeitungsweg, mit dem Lehrkräfte Vorgänge für Schüler praxistauglich abhaken.
- **Vorgang**: Eine konkrete, für einen oder mehrere Schüler nachzuverfolgende Anforderung, etwa die Rückgabe eines Elternbriefs, ein zu zeigendes Zeugnis oder eine Unterschrift. In der ersten Version wird ein Vorgang durch eine Moodle-Aktivität „Aufgabe“ umgesetzt.
- **Abhaken**: Das Markieren eines Vorgangs als erledigt für einen bestimmten Schüler.
- **Abhakprotokoll**: Die nachvollziehbare Aufzeichnung, welche Lehrkraft einen Vorgang für welchen Schüler zu welchem Zeitpunkt als erledigt markiert hat.
- **Schülertransparenz**: Eine Ansicht, in der Schüler ihre eigenen offenen bzw. erledigten Vorgänge einsehen können.
- **Moodle**: Die bevorzugte bestehende Plattform, weil Nutzerkonten und Kurskontext bereits vorhanden sind; eine Alternative bleibt zulässig, wenn sie die Anforderungen wesentlich besser erfüllt.
- **Kursmitgliedschaft**: Die bestehende Moodle-Einschreibung ist die maßgebliche Schülerquelle für das Abhaklisten-System. Namen und Zugehörigkeiten werden nicht manuell gepflegt.
- **Kursübergreifende Nutzbarkeit**: Der Ablauf muss für jeden Moodle-Kurs mit Lehrkräften und Schülern wiederverwendbar sein; ein einzelner Klassen-Kurs ist lediglich der erste produktive Einsatz.
- **Lehrkraft**: Eine im Kurs als Trainer eingetragene Person, die dieselben Vorgänge und Bearbeitungsrechte wie die andere Lehrkraft hat.
- **Teilmengenvorgang**: Ein Vorgang, der nur bestimmte Schüler eines Kurses betrifft. Er ist ausschließlich für diese Schüler sichtbar und wird bevorzugt über Moodle-Voraussetzungen, bei Bedarf über Gruppen, eingeschränkt.
- **Kursgebundener Kurzbefehl**: Ein Apple-Kurzbefehl, der fest einem Moodle-Kurs zugeordnet ist. Er ist der zentrale praxistaugliche Bearbeitungsweg für Abhaklisten: Lehrkräfte bearbeiten damit mehrere Vorgänge oder Schüler ohne die für die Moodle-Oberfläche unpraktischen Einzelschritte. Für jeden weiteren Kurs wird ein eigener Kurzbefehl eingerichtet; die erste Version bietet kein kursübergreifendes Auswahlmenü.
- **Praxistauglicher Bearbeitungsweg**: Ein Ablauf, mit dem Lehrkräfte Vorgänge im Unterricht zügig für mehrere Schüler bearbeiten können. Die Moodle-Oberfläche allein erfüllt diesen Anspruch für Abhaklisten nicht zuverlässig; sie bleibt jedoch Quelle für Status, Berechtigungen und Abhakprotokoll.
- **Lokaler Ausblendfilter**: Die gerätebezogene Liste der Vorgänge, die nur aus der Vorgangsliste dieses Kurzbefehls ausgeblendet werden. Er ändert weder Moodle noch die Schüleransicht oder die Arbeitsliste einer anderen Lehrkraft.
- **Vorgangsliste aufräumen**: Der Menübereich zum Verwalten des lokalen Ausblendfilters. Er bietet eine automatische Vollständigkeitsprüfung der noch sichtbaren Vorgänge und ein manuelles Ausblenden ausgewählter Vorgänge.

## Umfang der ersten Version

- Vorgänge lassen sich für mehrere Schüler anlegen und für einzelne oder mehrere Schüler als erledigt markieren.
- Die Lehrkraft kann offene Vorgänge auch aus der Schüleransicht einzeln oder gesammelt abhaken.
- Lehrkräfte können offene Vorgänge je Schüler und je Vorgang auswerten.
- Schülertransparenz wird von Beginn an berücksichtigt; falls sie sich nicht sinnvoll mit den übrigen Kernabläufen verbinden lässt, wird die Plattformentscheidung erneut geprüft.
- Ein Vorgang kann einen optionalen Abgabetermin haben; Erinnerungen und Dateien gehören nicht zur ersten Version.
- Schüler können nur ihre eigenen Vorgänge einsehen.
- Die Schüleransicht zeigt offene und erledigte eigene Vorgänge und bietet einen Filter auf ausschließlich offene Vorgänge; Daten anderer Schüler bleiben unsichtbar.
- Die Lehrkraftoberfläche muss auf dem iPhone schnell durchsuchbar, über eine Auswahl schnell auffindbar, zügig um neue Vorgänge ergänzbar und für Mehrfachauswahl übersichtlich sein.
- Der Apple-Kurzbefehl ist für den vorgesehenen, praxistauglichen Einsatz zentral. Moodle ohne Kurzbefehl bleibt eine technische Rückfallmöglichkeit, ist jedoch nicht der vorgesehene Bearbeitungsweg.
- Abhakänderungen müssen im Abhakprotokoll nachvollziehbar sein.
- Teilmengenvorgänge sind ein Ausnahmefall; für nicht betroffene Schüler bleiben sie vollständig unsichtbar.
- Die erste Version verwendet pro Moodle-Kurs einen eigenen kursgebundenen Kurzbefehl.
