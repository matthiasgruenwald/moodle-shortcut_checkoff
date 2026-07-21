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
    sources = {}
    for identifier, parameters in actions:
        if identifier != "is.workflow.actions.choosefromlist":
            continue
        prompt = parameters.get("WFChooseFromListActionPrompt")
        source = parameters.get("WFInput", {}).get("Value", {}).get("VariableName")
        sources[prompt] = source
    return sources


def text_action_strings(actions):
    for identifier, parameters in actions:
        if identifier == "is.workflow.actions.gettext":
            yield from strings(parameters.get("WFTextActionText", {}))


def dictionary_keys(actions):
    for identifier, parameters in actions:
        if identifier == "is.workflow.actions.getvalueforkey":
            yield from strings(parameters.get("WFDictionaryKey", {}))


def main() -> int:
    with SOURCE.open("rb") as source:
        workflow = plistlib.load(source)
    assert workflow.get("WFWorkflowName") == "Abhaklisten", "Kurzbefehlsname muss kurz bleiben"
    assert workflow.get("WFWorkflowIcon", {}).get("WFWorkflowIconGlyphNumber") == 61587, "Icon muss die Checklisten-Glyphe nutzen"
    actions = list(values(workflow["WFWorkflowActions"]))

    identifiers = [identifier for identifier, _ in actions]
    assert "is.workflow.actions.choosefrommenu" in identifiers, "Startmenü fehlt"
    assert "is.workflow.actions.notification" in identifiers, "Debug-Benachrichtigungen fehlen"
    assert "is.workflow.actions.alert" in identifiers, "Abschluss-Zusammenfassung fehlt"
    assert "is.workflow.actions.exit" in identifiers, "Fehlerpfad muss den Kurzbefehl stoppen"
    assert "is.workflow.actions.urlencode" in identifiers, "Neue Vorgangstitel müssen URL-kodiert werden"

    prompts = [
        parameters.get("WFChooseFromListActionPrompt", "")
        for identifier, parameters in actions
        if identifier == "is.workflow.actions.choosefromlist"
    ]
    assert "Vorgang auswählen" in prompts, "Weg Vorgänge fehlt"
    assert "Schüler auswählen" in prompts, "Weg Schüler fehlt"
    assert "Offene Schüler hinzufügen" in prompts, "Offene Schülerliste fehlt"
    assert "Erledigte Schüler kontrollieren/entfernen" in prompts, "Erledigte Schülerliste fehlt"
    assert "Offene Vorgänge hinzufügen" in prompts, "Offene Vorgangsliste fehlt"
    assert "Erledigte Vorgänge kontrollieren/entfernen" in prompts, "Erledigte Vorgangsliste fehlt"
    assert prompts.count("Offene Schüler hinzufügen") >= 2, "Neuer Vorgang muss direkt in den Schüler-Abhakflow springen"
    assert "Zielabschnitt auswählen" not in prompts, "Neuer Vorgang soll den hervorgehobenen Abschnitt automatisch nutzen"

    sources = prompt_sources(actions)
    assert sources["Offene Schüler hinzufügen"] == "Offene Schüler Auswahltexte"
    assert sources["Erledigte Schüler kontrollieren/entfernen"] == "Erledigte Schüler Auswahltexte"
    assert sources["Offene Vorgänge hinzufügen"] == "Offene Vorgang Auswahltexte Schüler"
    assert sources["Erledigte Vorgänge kontrollieren/entfernen"] == "Erledigte Vorgang Auswahltexte Schüler"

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
    assert "Schüler Dictionary" not in visible_strings, "Teilnehmerantwort ist eine Liste, kein users-Dictionary"
    assert "users" not in list(dictionary_keys(actions)), "Teilnehmerantwort darf nicht über users gelesen werden"
    assert "roles.1.shortname" not in list(dictionary_keys(actions)), "Rollen dürfen nicht über einen fragilen Pflichtpfad gelesen werden"
    assert r'"shortname"\s*:\s*"student"' in visible_strings, "Schüler müssen über die Moodle-Rolle student gefiltert werden"
    assert "courses.1.assignments" not in list(dictionary_keys(actions)), "Vorgänge dürfen nicht über den instabilen Aufgabenpfad gelesen werden"
    assert "modules" in list(dictionary_keys(actions)), "Kursmodule müssen aus Kursabschnitten gelesen werden"
    assert "modname" in list(dictionary_keys(actions)), "Nur Aufgabenmodule dürfen Vorgänge werden"
    assert "⟦" not in visible_strings and "⟧" not in visible_strings, "Moodle-IDs dürfen nicht sichtbar in Auswahllisten stehen"
    assert "Anzahl zu entfernende Schüler" in visible_strings, "Entfernen-Abfrage muss leere Auswahl überspringen"
    assert "Entfernen" in visible_strings and "Nicht entfernen" in visible_strings, "Rücknahmebestätigung fehlt"
    assert "🟩" in visible_strings and "🟥" in visible_strings, "Statusmarkierung fehlt"
    assert "── Erledigt ──" in visible_strings, "Status-Trenner fehlt"
    assert "Trenner wird ignoriert" in visible_strings, "Trenner muss beim Schreiben ignoriert werden"
    assert "Neuer Vorgang" in visible_strings, "Startmenü ist unvollständig"
    assert "Zusammenfassung" in visible_strings, "Abschlussmeldung muss Zusammenfassung heißen"
    assert "Mit OK bestätigen." in visible_strings, "Zusammenfassung muss bewusst bestätigt werden"
    assert "Aktivierte Schüler Zusammenfassung" in visible_strings, "Vorgangspfad muss aktivierte Schüler zusammenfassen"
    assert "Deaktivierte Schüler Zusammenfassung" in visible_strings, "Vorgangspfad muss deaktivierte Schüler zusammenfassen"
    assert "Aktivierte Vorgänge Zusammenfassung" in visible_strings, "Schülerpfad muss aktivierte Vorgänge zusammenfassen"
    assert "Deaktivierte Vorgänge Zusammenfassung" in visible_strings, "Schülerpfad muss deaktivierte Vorgänge zusammenfassen"
    assert "Änderungen Anzahl Zusammenfassung" in visible_strings, "Zusammenfassung darf nur nach geschriebenen Änderungen erscheinen"
    assert "Moodle-Basis/Moodle-Domain" in visible_strings, "Konfigurationskommentar zur Moodle-Basis fehlt"
    assert "teilbaren Vorlage sichtbar" in visible_strings, "Teilbare Konfiguration muss erklärt werden"
    assert "Laufzeitwert" not in visible_strings, "Nutzloser Token-Laufzeitwert-Umweg darf nicht im Kurzbefehl bleiben"
    assert "Debugmodus im folgenden" in visible_strings and "0 ist aus, 1 zeigt Benachrichtigungen" in visible_strings, "Konfigurationskommentar zum Debugmodus fehlt"
    assert "Für den Unterricht auf 0 lassen" in visible_strings, "Debugmodus soll standardmäßig aus sein"
    assert "Konfiguration prüfen" in visible_strings, "Platzhalterwerte müssen früh gemeldet werden"
    assert "Moodle-Abruf prüfen" in visible_strings, "Moodle-Fehlerantworten müssen früh gemeldet werden"
    assert "persönlichen Token in .env.abhaklisten.txt" in visible_strings, "Fehlerhinweis muss auf die Token-Datei zeigen"
    assert "MOODLE-TOKEN-HIER-EINTRAGEN" not in visible_strings, "Die Vorlage darf keinen Token-Platzhalter enthalten"
    assert "ALLOW_TOKEN_FILE" in visible_strings, "Dateibasierter Tokenzugriff muss ausdrücklich markiert sein"
    token_file_actions = [parameters for identifier, parameters in actions if identifier == "is.workflow.actions.documentpicker.open" and parameters.get("WFGetFilePath") == ".env.abhaklisten.txt"]
    assert token_file_actions and all(parameters.get("WFShowFilePicker") is False for parameters in token_file_actions), "Der Token muss ohne Dateiauswahl aus .env.abhaklisten.txt gelesen werden"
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
