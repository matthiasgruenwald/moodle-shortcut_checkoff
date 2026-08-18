#!/usr/bin/env python3
"""Static acceptance checks for Issue #12's exported Shortcut source."""

from pathlib import Path
import plistlib
import sys


SOURCE = Path(__file__).with_name("Abhaklisten.xml")


def values(actions):
    for action in actions:
        yield action["WFWorkflowActionIdentifier"], action.get(
            "WFWorkflowActionParameters", {}
        )


def strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for item in value.values():
            yield from strings(item)
    elif isinstance(value, list):
        for item in value:
            yield from strings(item)


def prompt_sources(actions):
    sources = []
    for identifier, parameters in actions:
        if identifier != "is.workflow.actions.choosefromlist":
            continue
        prompt = parameters.get("WFChooseFromListActionPrompt")
        source = parameters.get("WFInput", {}).get("Value", {}).get("VariableName")
        sources.append((prompt, source))
    return sources


def prompt_text(prompt):
    return "\n".join(strings(prompt))


def prompt_source_for(actions, label):
    matches = [
        source
        for prompt, source in prompt_sources(actions)
        if label in prompt_text(prompt)
    ]
    assert matches, f"Auswahlprompt fehlt: {label}"
    return matches[0]


def text_action_strings(actions):
    for identifier, parameters in actions:
        if identifier == "is.workflow.actions.gettext":
            yield from strings(parameters.get("WFTextActionText", {}))


def dictionary_keys(actions):
    for identifier, parameters in actions:
        if identifier == "is.workflow.actions.getvalueforkey":
            yield from strings(parameters.get("WFDictionaryKey", {}))


def action_text(parameters):
    return "\n".join(strings(parameters))


def next_action_index(actions, start, predicate):
    for index, (identifier, parameters) in enumerate(actions[start:], start):
        if predicate(identifier, parameters):
            return index
    raise AssertionError("Erwartete Aktion fehlt")


def main() -> int:
    with SOURCE.open("rb") as source:
        workflow = plistlib.load(source)
    assert workflow.get("WFWorkflowName") == "MoKA", "Kurzbefehlsname muss MoKA sein"
    assert workflow.get("WFWorkflowIcon", {}).get("WFWorkflowIconGlyphNumber") == 61587, "Icon muss die Checklisten-Glyphe nutzen"
    actions = list(values(workflow["WFWorkflowActions"]))

    identifiers = [identifier for identifier, _ in actions]
    assert "is.workflow.actions.choosefrommenu" in identifiers, "Startmenü fehlt"
    assert "is.workflow.actions.notification" in identifiers, "Debug-Benachrichtigungen fehlen"
    assert "is.workflow.actions.alert" in identifiers, "Abschluss-Zusammenfassung fehlt"
    assert "is.workflow.actions.exit" in identifiers, "Fehlerpfad muss den Kurzbefehl stoppen"
    assert "is.workflow.actions.urlencode" in identifiers, "Neue Vorgangstitel müssen URL-kodiert werden"
    filter_files = [
        parameters
        for identifier, parameters in actions
        if identifier == "is.workflow.actions.documentpicker.open"
        and "Ausblendfilter-Dateiname" in action_text(parameters.get("WFGetFilePath", {}))
    ]
    assert filter_files and all(parameters.get("WFShowFilePicker") is False for parameters in filter_files), "Lokaler Ausblendfilter muss ohne Dateiauswahl gelesen werden"
    filter_names = [
        parameters
        for identifier, parameters in actions
        if identifier == "is.workflow.actions.gettext"
        and parameters.get("CustomOutputName") == "Ausblendfilter-Dateiname"
    ]
    assert len(filter_names) == 1 and ".moka-ausblendfilter-" in action_text(filter_names[0]) and "Kurs-ID" in action_text(filter_names[0]), "Lokaler Ausblendfilter muss kursbezogen benannt werden"
    assert any(
        identifier == "is.workflow.actions.setitemname"
        and "Ausblendfilter-Dateiname" in action_text(parameters.get("WFName", {}))
        and "Ausblendfilter Speichertext" in action_text(parameters.get("WFInput", {}))
        for identifier, parameters in actions
    ), "Lokaler Ausblendfilter muss vor dem kursbezogenen Speichern zu Text werden"
    assert any(
        identifier == "is.workflow.actions.documentpicker.save"
        and parameters.get("WFAskWhereToSave") is False
        and parameters.get("WFSaveFileOverwrite") is True
        for identifier, parameters in actions
    ), "Lokaler Ausblendfilter muss ohne Rückfrage gespeichert werden"

    main_menu = next(
        parameters
        for identifier, parameters in actions
        if identifier == "is.workflow.actions.choosefrommenu"
        and parameters.get("WFMenuPrompt") == "MoKA"
    )
    assert main_menu.get("WFMenuItems") == ["Vorgänge", "Schüler", "Neuer Vorgang", "Vorgänge aufräumen"], "Aufräumen muss am Ende des Hauptmenüs stehen"

    prompts = [
        prompt_text(parameters.get("WFChooseFromListActionPrompt", ""))
        for identifier, parameters in actions
        if identifier == "is.workflow.actions.choosefromlist"
    ]
    assert any("Vorgang auswählen" in prompt for prompt in prompts), "Weg Vorgänge fehlt"
    assert any("Schüler auswählen" in prompt for prompt in prompts), "Weg Schüler fehlt"
    assert any("Offene abhaken" in prompt for prompt in prompts), "Offene Abhakliste fehlt"
    assert any("Erledigte prüfen/löschen" in prompt for prompt in prompts), "Erledigte Prüfliste fehlt"
    assert any("👁 Sichtbare Vorgänge" in prompt for prompt in prompts), "Manuelles Aufräumen muss sichtbare Vorgänge zeigen"
    assert any("🚫 Ausgeblendete Vorgänge" in prompt for prompt in prompts), "Manuelles Aufräumen muss ausgeblendete Vorgänge kontrollierbar machen"
    assert sum("Offene abhaken" in prompt for prompt in prompts) >= 3, "Alle offenen Listen brauchen Kurzprompt"
    assert "Zielabschnitt auswählen" not in prompts, "Neuer Vorgang soll den hervorgehobenen Abschnitt automatisch nutzen"

    assert prompt_source_for(actions, "Offene abhaken") == "Offene Schüler Auswahltexte"
    assert prompt_source_for(actions, "Erledigte prüfen/löschen") == "Erledigte Schüler Auswahltexte"
    assert any(source == "Offene Vorgang Auswahltexte Schüler" and "Offene abhaken" in prompt_text(prompt) for prompt, source in prompt_sources(actions)), "Offene Vorgangsliste muss den Schüler nennen"
    assert any(source == "Erledigte Vorgang Auswahltexte Schüler" and "Erledigte prüfen/löschen" in prompt_text(prompt) for prompt, source in prompt_sources(actions)), "Erledigte Vorgangsliste muss den Schüler nennen"
    assert prompt_source_for(actions, "👁 Sichtbare Vorgänge") == "Sichtbare Vorgang Auswahltexte"
    assert prompt_source_for(actions, "🚫 Ausgeblendete Vorgänge") == "Ausgeblendete Vorgang Auswahltexte"
    assert any("Schüler: " not in prompt and "Vorgang: " not in prompt and ": Offene abhaken" in prompt for prompt in prompts), "Kurzprompt darf keine eigene Kontextzeile haben"
    assert any("Schüler: " not in prompt and "Vorgang: " not in prompt and ": Erledigte prüfen/löschen" in prompt for prompt in prompts), "Erledigte Kurzprompt darf keine eigene Kontextzeile haben"

    texts = list(text_action_strings(actions))
    assert any("core_course_get_contents" in text for text in texts), "Sichtbarkeit wird nicht gelesen"
    assert not any("mod_assign_get_assignments" in text for text in texts), "Vorgänge müssen aus Kursinhalten kommen"
    assert sum("core_completion_get_activities_completion_status" in text for text in texts) >= 4, "Statusabgleich fehlt"
    overrides = [
        text for text in texts
        if "core_completion_override_activity_completion_status" in text
    ]
    assert len(overrides) >= 4, "Änderungsschreiben fehlt"
    assert sum("newstate=1" in text for text in overrides) >= 2, "Hinzufügen muss beide Wege abdecken"
    assert sum("newstate=0" in text for text in overrides) >= 2, "Entfernen muss beide Wege abdecken"
    assert any("core_courseformat_update_course" in text and "cm_duplicate" in text for text in texts), "Neuer Vorgang muss die Vorlage duplizieren"
    assert any("core_courseformat_update_course" in text and "cm_show" in text for text in texts), "Neuer Vorgang muss sichtbar geschaltet werden"
    assert any("core_courseformat_get_state" in text for text in texts), "Neuer Vorgang muss den hervorgehobenen Abschnitt aus dem Kurszustand lesen"
    assert any("core_update_inplace_editable" in text and "activityname" in text for text in texts), "Neuer Vorgang muss umbenannt werden"

    visible_strings = "\n".join(strings([parameters for _, parameters in actions]))
    config_text_indices = {}
    config_variable_indices = {}
    for index, (identifier, parameters) in enumerate(actions):
        if identifier == "is.workflow.actions.gettext":
            name = parameters.get("CustomOutputName")
            if name in {"Moodle-Basis", "Kurs-ID", "Debugmodus"}:
                config_text_indices[name] = index
        if identifier == "is.workflow.actions.setvariable":
            name = parameters.get("WFVariableName")
            if name in {"Moodle-Basis", "Kurs-ID", "Debugmodus"}:
                config_variable_indices[name] = index
    assert list(config_text_indices) == ["Moodle-Basis", "Kurs-ID", "Debugmodus"], "Konfigurationstexte müssen in gleicher Reihenfolge stehen"
    first_config = config_text_indices["Moodle-Basis"]
    last_config = config_text_indices["Debugmodus"]
    assert not any(identifier == "is.workflow.actions.setvariable" for identifier, _ in actions[first_config:last_config]), "Zwischen Konfigurationskommentar/Textfeldern darf keine Variablenzuweisung stehen"
    assert all(index > last_config for index in config_variable_indices.values()), "Konfigurationsvariablen sollen erst nach den Textfeldern gesetzt werden"
    rename_actions = [
        parameters for identifier, parameters in actions
        if identifier == "is.workflow.actions.gettext"
        and "core_update_inplace_editable" in "\n".join(strings(parameters))
    ]
    assert any("Neuer Vorgang Titel URL-kodiert" in "\n".join(strings(parameters)) for parameters in rename_actions), "Umbenennen muss die URL-kodierte Titelvariable verwenden"
    title_input_index = next_action_index(actions, 0, lambda identifier, parameters: identifier == "is.workflow.actions.ask" and parameters.get("CustomOutputName") == "Neuer Vorgang Titel")
    title_normalization_index = next_action_index(actions, title_input_index, lambda identifier, parameters: identifier == "is.workflow.actions.text.replace" and parameters.get("CustomOutputName") == "Neuer Vorgang Titel für Moodle")
    title_normalization = actions[title_normalization_index][1]
    assert title_normalization.get("WFReplaceTextFind", {}).get("Value", {}).get("string") == r"[\r\n]+", "Zeilenumbrüche im neuen Vorgang müssen vor Moodle ersetzt werden"
    assert title_normalization.get("WFReplaceTextReplace") == " ", "Zeilenumbrüche im neuen Vorgang müssen in ein Leerzeichen übergehen"
    encoded_title_index = next_action_index(actions, title_normalization_index, lambda identifier, parameters: identifier == "is.workflow.actions.urlencode" and parameters.get("CustomOutputName") == "Neuer Vorgang Titel URL-kodiert")
    assert "Neuer Vorgang Titel für Moodle" in "\n".join(strings(actions[encoded_title_index][1])), "Nur der für Moodle normalisierte Titel darf URL-kodiert werden"
    assert "Schüler Dictionary" not in visible_strings, "Teilnehmerantwort ist eine Liste, kein users-Dictionary"
    assert "users" not in list(dictionary_keys(actions)), "Teilnehmerantwort darf nicht über users gelesen werden"
    student_urls = [text for text in texts if "core_enrol_get_enrolled_users" in text]
    assert student_urls and all(
        "options%5B0%5D%5Bname%5D=sortby" in text
        and "options%5B0%5D%5Bvalue%5D=lastname" in text
        and "options%5B1%5D%5Bname%5D=sortdirection" in text
        and "options%5B1%5D%5Bvalue%5D=ASC" in text
        for text in student_urls
    ), "Schülerlisten müssen nach Nachname aufsteigend aus Moodle geladen werden"
    assert "roles.1.shortname" not in list(dictionary_keys(actions)), "Rollen dürfen nicht über einen fragilen Pflichtpfad gelesen werden"
    assert r'"shortname"\s*:\s*"student"' in visible_strings, "Schüler müssen über die Moodle-Rolle student gefiltert werden"
    assert "courses.1.assignments" not in list(dictionary_keys(actions)), "Vorgänge dürfen nicht über den instabilen Aufgabenpfad gelesen werden"
    assert "modules" in list(dictionary_keys(actions)), "Kursmodule müssen aus Kursabschnitten gelesen werden"
    assert "modname" in list(dictionary_keys(actions)), "Nur Aufgabenmodule dürfen Vorgänge werden"
    assert "visible" in list(dictionary_keys(actions)), "Nur aktuell sichtbare Vorgänge dürfen aufgeräumt werden"
    assert "⟦" not in visible_strings and "⟧" not in visible_strings, "Moodle-IDs dürfen nicht sichtbar in Auswahllisten stehen"
    assert "Anzahl zu entfernende Schüler" in visible_strings, "Entfernen-Abfrage muss leere Auswahl überspringen"
    assert "Entfernen" in visible_strings and "Nicht entfernen" in visible_strings, "Rücknahmebestätigung fehlt"
    assert "🟩" in visible_strings and "🟥" in visible_strings, "Statusmarkierung fehlt"
    assert "── Erledigt ──" in visible_strings, "Status-Trenner fehlt"
    assert "Trenner wird ignoriert" in visible_strings, "Trenner muss beim Schreiben ignoriert werden"
    assert "Neuer Vorgang" in visible_strings, "Startmenü ist unvollständig"
    assert "Vorgänge aufräumen" in visible_strings and "Manuell aufräumen" in visible_strings, "Manueller Aufräumweg fehlt"
    assert "Automatisch aufräumen" in visible_strings, "Automatischer Aufräumweg fehlt"
    assert "Automatisch neu ausgeblendete Vorgänge" in visible_strings, "Automatische Kontrollansicht fehlt"
    assert "Keine neuen vollständig erledigten Vorgänge" in visible_strings, "Automatischer Leerlauf braucht eine klare Rückmeldung"
    assert "Wegen Statusfehler übersprungen" in visible_strings, "Fehlerhafte Statusprüfungen müssen eindeutig benannt werden"
    assert "Bereits lokal ausgeblendet" in visible_strings, "Automatischer Leerlauf muss vorhandene lokale Ausblendungen erklären"
    assert "lokal ausgeblendet" in visible_strings.lower() and "lokal wieder eingeblendet" in visible_strings.lower(), "Aufräumen braucht eine klare lokale Rückmeldung"
    assert "Ausgeblendet:\n" not in visible_strings and "Wieder eingeblendet:\n" not in visible_strings, "Aufräumzusammenfassung darf die Zählerzeilen nicht wiederholen"
    assert "Lokal ausgeblendete Vorgänge Anzeige" in visible_strings and "Lokal wieder eingeblendete Vorgänge Anzeige" in visible_strings, "Aufräumzusammenfassung muss Detailvariablen nutzen"
    assert "24 Aufräumen gestartet" in visible_strings and "25 Ausblend-Auswahl" in visible_strings and "26 Wiederherstell-Auswahl" in visible_strings and "27 Aufräumen beendet" in visible_strings, "Debugmodus muss den Aufräumweg melden"
    assert "Ausblendfilter" in visible_strings, "Lokaler Speicherweg muss im Kurzbefehl erklärt sein"
    assert "Der lokale Ausblendfilter wird hier nicht angewendet" in visible_strings, "Schülerpfad muss lokal ausgeblendete Moodle-Vorgänge weiter zeigen"
    assert "Vorgangliste Schüler Vorgang Ausblendfilter" not in visible_strings, "Schülerpfad darf nicht durch den lokalen Ausblendfilter gefiltert werden"
    assert "Keine sichtbaren Vorgänge" in visible_strings, "Leere Vorgangslisten müssen klar erklärt werden"
    assert "Vorgang Auswahltexte Anzahl" in visible_strings and "Sichtbare Vorgang Auswahltexte Anzahl" in visible_strings and "Ausgeblendete Vorgang Auswahltexte Anzahl" in visible_strings, "Normale und manuelle Vorgangsauswahl müssen leere Listen vorab prüfen"
    assert any(identifier == "is.workflow.actions.list" and parameters.get("CustomOutputName") == "Lokal ausgeblendete Vorgänge leer" and parameters.get("WFItems") == [] for identifier, parameters in actions), "Die Aufräumzusammenfassung muss ohne Auswahl bei null beginnen"
    assert any(identifier == "is.workflow.actions.list" and parameters.get("CustomOutputName") == "Lokal wieder eingeblendete Vorgänge leer" and parameters.get("WFItems") == [] for identifier, parameters in actions), "Die Wiederherstellungszusammenfassung muss ohne Auswahl bei null beginnen"
    cleanup_start = next_action_index(actions, 0, lambda identifier, parameters: identifier == "is.workflow.actions.choosefrommenu" and parameters.get("WFMenuItemTitle") == "Vorgänge aufräumen")
    main_menu_group = actions[cleanup_start][1].get("GroupingIdentifier")
    cleanup_end = next_action_index(actions, cleanup_start + 1, lambda identifier, parameters: identifier == "is.workflow.actions.choosefrommenu" and parameters.get("GroupingIdentifier") == main_menu_group and parameters.get("WFControlFlowMode") == 2)
    automatic_start = next_action_index(actions, cleanup_start, lambda identifier, parameters: identifier == "is.workflow.actions.choosefrommenu" and parameters.get("WFMenuItemTitle") == "Automatisch aufräumen")
    manual_start = next_action_index(actions, cleanup_start, lambda identifier, parameters: identifier == "is.workflow.actions.choosefrommenu" and parameters.get("WFMenuItemTitle") == "Manuell aufräumen")
    automatic_actions = actions[automatic_start:manual_start]
    assert any(identifier == "is.workflow.actions.downloadurl" for identifier, _ in automatic_actions), "Automatisches Aufräumen muss Statusprüfungen starten"
    assert any(identifier == "is.workflow.actions.repeat.each" and "Sichtbare Vorgang Auswahltexte" in action_text(parameters) for identifier, parameters in automatic_actions), "Automatisches Aufräumen muss alle sichtbaren Vorgänge prüfen"
    assert any(identifier == "is.workflow.actions.repeat.each" and "Schüler Antwort" in action_text(parameters) for identifier, parameters in automatic_actions), "Automatisches Aufräumen muss die eingeschriebenen Schüler prüfen"
    assert any(identifier == "is.workflow.actions.conditional" and "Automatisch Statusfehler Anzahl" in action_text(parameters) for identifier, parameters in automatic_actions), "Statusfehler müssen den Ausblendpfad sperren"
    assert any(identifier == "is.workflow.actions.conditional" and "Automatisch offene Schüler Anzahl" in action_text(parameters) for identifier, parameters in automatic_actions), "Offene Schüler müssen den Ausblendpfad sperren"
    assert any(identifier == "is.workflow.actions.appendvariable" and parameters.get("WFVariableName") == "Automatisch wegen Statusfehler übersprungene Vorgänge" for identifier, parameters in automatic_actions), "Fehlerhafte Vorgänge müssen übersprungen werden"
    assert any(identifier == "is.workflow.actions.appendvariable" and parameters.get("WFVariableName") == "Automatisch neu ausgeblendete Vorgänge" for identifier, parameters in automatic_actions), "Nur vollständig erledigte Vorgänge dürfen automatisch ausgeblendet werden"
    assert any(identifier == "is.workflow.actions.choosefromlist" and parameters.get("WFInput", {}).get("Value", {}).get("VariableName") == "Automatisch neu ausgeblendete Vorgänge" for identifier, parameters in automatic_actions), "Die automatische Kontrolle darf nur neue Ausblendungen zeigen"
    assert "Repeat Item 3" in "\n".join(action_text(parameters) for _, parameters in automatic_actions), "Automatische Statuslisten müssen die dritte Repeat-Ebene lesen"
    assert "28 Automatik Vorgang geprüft" in visible_strings and "erledigt=" in visible_strings and "offen=" in visible_strings and "fehler=" in visible_strings, "Debugmodus muss je Vorgang erledigt/offen/fehlerhaft zusammenfassen"
    assert not any(identifier == "is.workflow.actions.downloadurl" for identifier, _ in actions[manual_start:cleanup_end]), "Manuelles Aufräumen darf keine Moodle-Statusserie starten"
    assert "Zusammenfassung" in visible_strings, "Abschlussmeldung muss Zusammenfassung heißen"
    assert "Mit OK bestätigen." in visible_strings, "Zusammenfassung muss bewusst bestätigt werden"
    assert "Abgehakt:" in visible_strings, "Zusammenfassung muss abgehakte Einträge klar benennen"
    assert "Entfernt:" in visible_strings, "Zusammenfassung muss entfernte Einträge klar benennen"
    assert "Abgehakt (￼):\n" in visible_strings, "Vorgangszusammenfassung muss die Anzahl abgehakter Schüler im Header zeigen"
    assert "Entfernt (￼):\n" in visible_strings, "Vorgangszusammenfassung muss die Anzahl entfernter Schüler im Header zeigen"
    assert "Aktiviert:" not in visible_strings, "Zusammenfassung soll nicht mehr Aktiviert sagen"
    assert "Deaktiviert:" not in visible_strings, "Zusammenfassung soll nicht mehr Deaktiviert sagen"
    assert "Aktivierte Schüler Zusammenfassung" in visible_strings, "Vorgangspfad muss aktivierte Schüler zusammenfassen"
    assert "Deaktivierte Schüler Zusammenfassung" in visible_strings, "Vorgangspfad muss deaktivierte Schüler zusammenfassen"
    assert "Aktivierte Vorgänge Zusammenfassung" in visible_strings, "Schülerpfad muss aktivierte Vorgänge zusammenfassen"
    assert "Deaktivierte Vorgänge Zusammenfassung" in visible_strings, "Schülerpfad muss deaktivierte Vorgänge zusammenfassen"
    assert "Änderungen Anzahl Zusammenfassung" in visible_strings, "Zusammenfassung muss auch null Änderungen zählen können"
    assert "Keine Änderung vorgenommen." in visible_strings, "Zusammenfassung muss den Leerlauf klar benennen"
    assert "Automatisch sichtbarer Vorgang" in visible_strings, "Automatisches Aufräumen muss den äußeren Vorgang stabil zwischenspeichern"
    assert "Moodle-Basis/Moodle-Domain" in visible_strings, "Konfigurationskommentar zur Moodle-Basis fehlt"
    assert "teilbaren Vorlage sichtbar" in visible_strings, "Teilbare Konfiguration muss erklärt werden"
    assert "Laufzeitwert" not in visible_strings, "Nutzloser Token-Laufzeitwert-Umweg darf nicht im Kurzbefehl bleiben"
    assert "Debugmodus im folgenden" in visible_strings and "0 ist aus, 1 zeigt Benachrichtigungen" in visible_strings, "Konfigurationskommentar zum Debugmodus fehlt"
    assert "Für den Unterricht auf 0 lassen" in visible_strings, "Debugmodus soll standardmäßig aus sein"
    assert "Konfiguration prüfen" in visible_strings, "Platzhalterwerte müssen früh gemeldet werden"
    assert "Moodle-Abruf prüfen" in visible_strings, "Moodle-Fehlerantworten müssen früh gemeldet werden"
    assert "persönlichen Token in .env.moka.txt" in visible_strings, "Fehlerhinweis muss auf die Token-Datei zeigen"
    assert ".env.abhaklisten.txt" not in visible_strings, "Alter Token-Dateiname darf nicht mehr im Kurzbefehl stehen"
    assert "Der gespeicherte persönliche Moodle-Token ist nicht mehr gültig" in visible_strings, "Ungültige gespeicherte Tokens müssen in die Erneuerung führen"
    assert "Der persönliche Moodle-Token ist weiterhin nicht gültig" in visible_strings, "Auch nach Erneuerung darf invalidtoken keine Rohantwort zeigen"
    assert "wird jetzt ersetzt" in visible_strings, "Token-Erneuerung muss vor der erneuten Einrichtung erklärt werden"
    assert visible_strings.count("Persönlichen Moodle-Token einfügen") >= 2, "Token-Erneuerung muss den bestehenden Eingabeablauf wiederverwenden"
    assert r'"errorcode"\s*:\s*"invalidtoken"' in visible_strings, "invalidtoken muss als Moodle-errorcode erkannt werden"
    assert not any(identifier == "is.workflow.actions.text.match" and parameters.get("WFMatchTextPattern") == "invalidtoken" for identifier, parameters in actions), "invalidtoken darf nicht als freier Text im Kursinhalt gesucht werden"
    assert r'"exception"|"errorcode"|invalidparameter|dml_missing_record_exception' in visible_strings, "Allgemeine Moodle-Fehlerprüfung darf invalidtoken nicht mehr roh behandeln"
    assert r'"exception"|"errorcode"|invalidtoken|invalidparameter|dml_missing_record_exception' not in visible_strings, "invalidtoken darf nicht im allgemeinen Rohantwort-Fehlerpfad landen"
    for label in ("Kursinhalt", "Schüler"):
        initial_download = next_action_index(actions, 0, lambda identifier, parameters: identifier == "is.workflow.actions.downloadurl" and parameters.get("CustomOutputName") == f"{label} Antwort")
        token_check = next_action_index(actions, initial_download, lambda identifier, parameters: identifier == "is.workflow.actions.text.match" and parameters.get("CustomOutputName") == f"{label} Tokenfehler Treffer")
        renew_alert = next_action_index(actions, token_check, lambda identifier, parameters: identifier == "is.workflow.actions.alert" and "wird jetzt ersetzt" in action_text(parameters))
        token_prompt = next_action_index(actions, renew_alert, lambda identifier, parameters: identifier == "is.workflow.actions.ask" and parameters.get("WFAskActionPrompt") == "Persönlichen Moodle-Token einfügen")
        token_save = next_action_index(actions, token_prompt, lambda identifier, parameters: identifier == "is.workflow.actions.documentpicker.save" and parameters.get("WFAskWhereToSave") is False and parameters.get("WFSaveFileOverwrite") is True)
        retry_download = next_action_index(actions, token_save, lambda identifier, parameters: identifier == "is.workflow.actions.downloadurl" and parameters.get("CustomOutputName") == f"{label} Antwort")
        safe_invalid_stop = next_action_index(actions, retry_download, lambda identifier, parameters: identifier == "is.workflow.actions.text.match" and parameters.get("CustomOutputName") == f"{label} nach Erneuerung Tokenfehler Treffer")
        general_error = next_action_index(actions, safe_invalid_stop, lambda identifier, parameters: identifier == "is.workflow.actions.text.match" and parameters.get("CustomOutputName") == f"{label} Fehler Treffer")
        assert initial_download < token_check < renew_alert < token_prompt < token_save < retry_download < safe_invalid_stop < general_error, f"{label}: Token-Erneuerung muss vor allgemeiner Fehlerprüfung liegen"
    assert "MOODLE-TOKEN-HIER-EINTRAGEN" not in visible_strings, "Die Vorlage darf keinen Token-Platzhalter enthalten"
    assert "ALLOW_TOKEN_FILE" in visible_strings, "Dateibasierter Tokenzugriff muss ausdrücklich markiert sein"
    token_file_actions = [parameters for identifier, parameters in actions if identifier == "is.workflow.actions.documentpicker.open" and parameters.get("WFGetFilePath") == ".env.moka.txt"]
    assert token_file_actions and all(parameters.get("WFShowFilePicker") is False for parameters in token_file_actions), "Der Token muss ohne Dateiauswahl aus .env.moka.txt gelesen werden"
    save_actions = [parameters for identifier, parameters in actions if identifier == "is.workflow.actions.documentpicker.save"]
    assert any(parameters.get("WFAskWhereToSave") is False and parameters.get("WFSaveFileOverwrite") is True for parameters in save_actions), "Die Token-Datei muss ohne Rückfrage im Standardordner aktualisiert werden"
    assert "Moodle-Token einrichten" in visible_strings, "Ersteinrichtung muss erklärt werden"
    assert "/user/managetoken.php" in visible_strings, "Ersteinrichtung muss die Moodle-Schlüssel-Seite öffnen"
    assert "([A-Za-z0-9]{24,})" in visible_strings, "Token-Datei darf nur mit plausiblem Tokenwert den Moodle-Abruf freigeben"
    assert "Moodle-Token prüfen" in visible_strings, "Unplausible Token-Eingaben müssen vor dem Moodle-Abruf stoppen"
    assert "00 Token-Eingabe geprüft" in visible_strings and "00 Token-Datei geprüft" in visible_strings, "Debugmodus muss bereits bei der Tokenprüfung melden"
    assert "Fehler Treffer" in visible_strings, "Moodle-Fehlerantwort muss vor dem Listenaufbau geprüft werden"
    assert "Titel für neuen Vorgang" in visible_strings, "Titelabfrage für neuen Vorgang fehlt"
    assert "Neuer Vorgang Titel URL-kodiert" in visible_strings, "Titel muss vor dem Moodle-Aufruf URL-kodiert werden"
    assert "Vorgang angelegt:" in visible_strings, "Neuer Vorgang braucht eine Abschlussbestätigung"
    assert "Jetzt Schüler abhaken." in visible_strings, "Nach neuem Vorgang muss direkt der Abhakflow folgen"
    assert "CMID:" in visible_strings, "Bestätigung für neuen Vorgang muss die CMID zeigen"
    assert "Vorlage CMID" in visible_strings, "Vorlage muss intern gefunden werden"
    assert "Debugmodus" in visible_strings, "Debugmodus fehlt"
    assert "08 Statusantwort erhalten" in visible_strings, "Statusantwort muss debugbar sein"
    assert "12 Treffer geprüft" in visible_strings, "Statustreffer muss debugbar sein"
    assert "18 Kopierantwort erhalten" in visible_strings, "Kopieren muss debugbar sein"
    assert "16 Hervorgehobener Abschnitt" in visible_strings, "Automatischer Zielabschnitt muss debugbar sein"
    assert "23 Sichtbar schalten bestätigt" in visible_strings, "Sichtbarkeit muss debugbar sein"
    assert "Repeat Item 2" in visible_strings, "Innere Wiederholungen müssen Repeat Item 2 nutzen"
    assert "Offene Vorgang Auswahltexte Schüler" in visible_strings, "Schülerpfad braucht eigene offene Vorgänge"
    assert "Erledigte Vorgang Auswahltexte Schüler" in visible_strings, "Schülerpfad braucht eigene erledigte Vorgänge"
    assert "details.1.name" not in list(dictionary_keys(actions)), "Statusantwort enthält keinen Vorgangsnamen"
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except AssertionError as error:
        print(f"Issue-12-Vertrag nicht erfüllt: {error}", file=sys.stderr)
        raise SystemExit(1)
