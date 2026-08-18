#!/usr/bin/env python3
"""Generate the course-bound Moodle checklist Shortcut for Issue #12."""
from pathlib import Path
import plistlib
import uuid

FFFC = "￼"
actions = []
TOKEN_FILENAME = ".env.moka.txt"


def u(): return str(uuid.uuid4()).upper()
def out(uid, name): return {"OutputUUID": uid, "OutputName": name, "Type": "ActionOutput"}
def var(name): return {"VariableName": name, "Type": "Variable"}
def attachment(ref): return {"Value": ref, "WFSerializationType": "WFTextTokenAttachment"}
def if_input(ref): return {"Type": "Variable", "Variable": attachment(ref)}
def token(*parts):
    text, links = "", {}
    for part in parts:
        if isinstance(part, str): text += part
        else:
            offset = len(text.encode("utf-16-le")) // 2
            links[f"{{{offset}, 1}}"] = part
            text += FFFC
    value = {"string": text}
    if links: value["attachmentsByRange"] = links
    return {"Value": value, "WFSerializationType": "WFTextTokenString"}
def add(identifier, params=None, uid=None, name=None):
    params = dict(params or {})
    if uid: params["UUID"] = uid
    if name: params["CustomOutputName"] = name
    actions.append({"WFWorkflowActionIdentifier": f"is.workflow.actions.{identifier}", "WFWorkflowActionParameters": params})
def note(text): add("comment", {"WFCommentActionText": text})
def text(value, name):
    uid = u(); add("gettext", {"WFTextActionText": token(value)}, uid, name); return uid
def ask(prompt, name):
    uid = u(); add("ask", {"WFAskActionPrompt": prompt, "WFInputType": "Text"}, uid, name); return uid
def open_file(path, name):
    uid = u(); add("documentpicker.open", {"WFGetFilePath": path, "WFFileErrorIfNotFound": False, "WFShowFilePicker": False}, uid, name); return uid
def set_name(source, filename, name):
    uid = u(); add("setitemname", {"WFInput": attachment(source), "WFName": filename}, uid, name); return uid
def save_file(source, name):
    uid = u(); add("documentpicker.save", {"WFInput": attachment(source), "WFAskWhereToSave": False, "WFSaveFileOverwrite": True}, uid, name); return uid
def load_local_filter(filename):
    uid = u(); add("documentpicker.open", {"WFGetFilePath": token(filename), "WFFileErrorIfNotFound": False, "WFShowFilePicker": False}, uid, "Ausblendfilter-Datei")
    contents = text(FFFC, "Ausblendfilter gelesen")
    actions[-1]["WFWorkflowActionParameters"]["WFTextActionText"] = token(out(uid, "Ausblendfilter-Datei"))
    return contents
def save_local_filter(source, filename):
    materialized = text(FFFC, "Ausblendfilter Speichertext")
    actions[-1]["WFWorkflowActionParameters"]["WFTextActionText"] = token(source)
    uid = u(); add("setitemname", {"WFInput": attachment(out(materialized, "Ausblendfilter Speichertext")), "WFName": token(filename)}, uid, "Ausblendfilter-Datei benannt")
    save_file(out(uid, "Ausblendfilter-Datei benannt"), "Ausblendfilter-Datei gespeichert")
def get(source, key, name):
    uid = u(); add("getvalueforkey", {"WFInput": attachment(source), "WFDictionaryKey": token(key), "WFGetDictionaryValueType": "Value"}, uid, name); return uid
def _url(function, extra, name):
    uid = u(); add("gettext", {"WFTextActionText": token(var("REST-Endpunkt"), "?wstoken=", var("Moodle-Token"), "&wsfunction=", function, "&moodlewsrestformat=json", extra)}, uid, name); return uid
def download(url_uid, name):
    uid = u(); add("downloadurl", {"WFURL": token(out(url_uid, name.replace(" Antwort", " URL"))), "WFHTTPMethod": "GET"}, uid, name); return uid
def url_encode(source, name):
    uid = u(); add("urlencode", {"WFEncodeMode": "Encode", "WFInput": token(source)}, uid, name); return uid
def choose(prompt, source, multi=False, name="Auswahl"):
    uid = u(); p={"WFChooseFromListActionPrompt": prompt, "WFInput": attachment(source)}
    if multi: p["WFChooseFromListActionSelectMultiple"] = True
    add("choosefromlist", p, uid, name); return uid
def contextual_prompt(context_ref, action_label):
    return token(context_ref, ": ", action_label)
def replace_text(source, find, replace, name, regex=False):
    uid = u(); add("text.replace", {"WFInput": token(source), "WFReplaceTextFind": token(find), "WFReplaceTextReplace": replace, "WFReplaceTextRegularExpression": regex}, uid, name); return uid
def replace_marker(source, find, replace, name):
    return replace_text(source, "^" + find + " ", replace + " ", name, regex=True)
def strip_marker(source, name):
    no_open = replace_marker(source, "🟥", "", name + " ohne offen")
    return replace_marker(out(no_open, name + " ohne offen"), "🟩", "", name)
def summary_name(source, name):
    stripped = strip_marker(source, f"{name} ohne Marker")
    return replace_text(out(stripped, f"{name} ohne Marker"), r" \[\d+\]$", "", name, regex=True)
def cleanup_summary_name(source, name):
    no_visible = replace_marker(source, "👁", "", f"{name} ohne sichtbar")
    no_hidden = replace_marker(out(no_visible, f"{name} ohne sichtbar"), "🚫", "", f"{name} ohne ausgeblendet")
    return replace_text(out(no_hidden, f"{name} ohne ausgeblendet"), r" \[\d+\]$", "", name, regex=True)
def summary_value(count_ref, list_var_name, output_var_name):
    def has_values():
        line = text(FFFC, output_var_name); actions[-1]["WFWorkflowActionParameters"]["WFTextActionText"] = token(var(list_var_name))
        setvar(out(line, output_var_name), output_var_name)
    def no_values():
        line = text("keine", output_var_name)
        setvar(out(line, output_var_name), output_var_name)
    if_count_positive_else(count_ref, has_values, no_values)
def summary_alert(title, *body_parts):
    add("alert", {"WFAlertActionTitle": token("Zusammenfassung"), "WFAlertActionMessage": token(*body_parts, "\n\nMit OK bestätigen.")})
def stop_shortcut():
    add("exit", {})
def stop_with_alert(title, *body_parts):
    add("alert", {"WFAlertActionTitle": token(title), "WFAlertActionMessage": token(*body_parts)})
    stop_shortcut()
def if_text_equals(source, expected, body):
    g=u(); add("conditional", {"GroupingIdentifier":g,"WFControlFlowMode":0,"WFCondition":4,"WFConditionalActionString":expected,"WFInput":if_input(source)})
    body()
    add("conditional", {"GroupingIdentifier":g,"WFControlFlowMode":2})
def if_has_value_else(source, true_body, false_body):
    note("- Die Einstellungsdatei wird auf einen gespeicherten Token geprüft.\n- Fehlt er, beginnt die persönliche Einrichtung.")
    g=u(); add("conditional", {"GroupingIdentifier":g,"WFControlFlowMode":0,"WFCondition":100,"WFInput":if_input(source)})
    true_body()
    add("conditional", {"GroupingIdentifier":g,"WFControlFlowMode":1})
    false_body()
    add("conditional", {"GroupingIdentifier":g,"WFControlFlowMode":2})
def stop_if_placeholder(source, placeholder, label):
    note("- Pflichtkonfiguration wird vor dem Moodle-Abruf geprüft.\n- Bei einem Platzhalterwert stoppt der Kurzbefehl mit einem klaren Hinweis.")
    if_text_equals(source, placeholder, lambda: stop_with_alert("Konfiguration prüfen", label, " ist noch nicht eingetragen.\n\nBitte die sichtbaren Konfigurationsfelder oben im Kurzbefehl prüfen."))
def stop_if_moodle_error(response_ref, label):
    response_text=text(FFFC, f"{label} Fehlerprüfung Text")
    actions[-1]["WFWorkflowActionParameters"]["WFTextActionText"] = token(response_ref)
    error_match=u(); add("text.match", {"WFMatchTextPattern": r'"exception"|"errorcode"|invalidparameter|dml_missing_record_exception', "text": token(out(response_text, f"{label} Fehlerprüfung Text"))}, error_match, f"{label} Fehler Treffer")
    error_count=count(out(error_match, f"{label} Fehler Treffer"), f"{label} Fehler Anzahl")
    note("- Moodle-Fehlerantworten werden vor dem Listenaufbau erkannt.\n- Sonst würden Fehlerobjekte als ein Kursabschnitt oder ein Nutzer gezählt.")
    if_count_positive(out(error_count, f"{label} Fehler Anzahl"), lambda: stop_with_alert("Moodle-Abruf prüfen", label, " konnte nicht geladen werden.\n\nBitte Moodle-Basis und Kurs-ID im Kurzbefehl sowie den persönlichen Token in ", TOKEN_FILENAME, " prüfen.\n\nAntwort:\n", out(response_text, f"{label} Fehlerprüfung Text")))
def invalid_token_count(response_ref, label):
    response_text=text(FFFC, f"{label} Tokenprüfung Text")
    actions[-1]["WFWorkflowActionParameters"]["WFTextActionText"] = token(response_ref)
    invalid_match=u(); add("text.match", {"WFMatchTextPattern": r'"errorcode"\s*:\s*"invalidtoken"', "text": token(out(response_text, f"{label} Tokenprüfung Text"))}, invalid_match, f"{label} Tokenfehler Treffer")
    return count(out(invalid_match, f"{label} Tokenfehler Treffer"), f"{label} Tokenfehler Anzahl")
def stop_if_invalid_token(response_ref, label):
    invalid_count = invalid_token_count(response_ref, f"{label} nach Erneuerung")
    note("- Ein weiterhin ungültiger Token stoppt ohne Moodle-Rohantwort.\n- Token, Adresse und IDs werden nicht angezeigt.")
    if_count_positive(out(invalid_count, f"{label} nach Erneuerung Tokenfehler Anzahl"), lambda: stop_with_alert("Moodle-Token erneuern", "Der persönliche Moodle-Token ist weiterhin nicht gültig.\n\nBitte den persönlichen Schlüssel in Moodle zurücksetzen und den Kurzbefehl erneut starten."))
def renew_token_if_invalid(response_ref, label, reload_body, setup_body):
    setvar(response_ref, f"{label} Antwort")
    invalid_count = invalid_token_count(var(f"{label} Antwort"), label)
    note("- Bei invalidtoken ist der gespeicherte persönliche Schlüssel unbrauchbar.\n- Dann wird der normale Token-Einrichtungsablauf erneut gestartet.")
    def renew_token():
        add("alert", {"WFAlertActionTitle": token("Moodle-Token erneuern"), "WFAlertActionMessage": token("Der gespeicherte persönliche Moodle-Token ist nicht mehr gültig und wird jetzt ersetzt.")})
        setup_body()
        refreshed = reload_body()
        setvar(out(refreshed, f"{label} Antwort"), f"{label} Antwort")
    if_count_positive(out(invalid_count, f"{label} Tokenfehler Anzahl"), renew_token)
    stop_if_invalid_token(var(f"{label} Antwort"), label)
    return var(f"{label} Antwort")
def match_id(source, item_name, id_name):
    m = u(); add("text.match", {"WFMatchTextPattern": r".*\[(\d+)\]$", "text": token(source)}, m, item_name)
    current = u(); add("text.match.getgroup", {"WFGetGroupType": "Group At Index", "matches": attachment(out(m, item_name))}, current, id_name)
    return current
def hidden_activity_count(cmid_ref, label):
    match = u(); add("text.match", {"WFMatchTextPattern": token(r"\[", cmid_ref, r"\]"), "text": token(var("Lokaler Ausblendfilter"))}, match, f"{label} Ausblendfilter Treffer")
    return count(out(match, f"{label} Ausblendfilter Treffer"), f"{label} Ausblendfilter Anzahl")
def match_group(source, pattern, item_name, group_name):
    m = u(); add("text.match", {"WFMatchTextPattern": pattern, "text": token(source)}, m, item_name)
    current = u(); add("text.match.getgroup", {"WFGetGroupType": "Group At Index", "matches": attachment(out(m, item_name))}, current, group_name)
    return current
def token_match(source, label):
    m = u(); add("text.match", {"WFMatchTextPattern": r"([A-Za-z0-9]{24,})", "text": token(source)}, m, f"{label} Treffer")
    return m
def first_match(matches_uid, label):
    uid = u(); add("text.match.getgroup", {"WFGetGroupType": "Group At Index", "matches": attachment(out(matches_uid, f"{label} Treffer"))}, uid, label)
    return uid
def loop(source, body):
    note("- Die folgende Liste wird Eintrag für Eintrag geprüft.\n- Passende Werte werden für die nächsten Schritte übernommen.")
    g=u(); add("repeat.each", {"GroupingIdentifier":g,"WFControlFlowMode":0,"WFInput":attachment(source)}); body(); add("repeat.each", {"GroupingIdentifier":g,"WFControlFlowMode":2},u())
def setvar(source, name): add("setvariable", {"WFVariableName":name,"WFInput":attachment(source)})
def count(source, name):
    uid = u(); add("count", {"WFInput": attachment(source), "Input": attachment(source)}, uid, name); return uid
def student_role_count(source, label):
    role_text=text(FFFC, f"{label} Rollen Text"); actions[-1]["WFWorkflowActionParameters"]["WFTextActionText"] = token(source)
    role_match=u(); add("text.match", {"WFMatchTextPattern": r'"shortname"\s*:\s*"student"', "text": token(out(role_text, f"{label} Rollen Text"))}, role_match, f"{label} Rollen Treffer")
    return count(out(role_match, f"{label} Rollen Treffer"), f"{label} Rollen Anzahl")
def debug_notify(title, *body_parts):
    note("- Debugmodus steuert diese Benachrichtigung.\n- Bei Wert 1 wird der aktuelle Abrufzustand gezeigt.")
    g=u(); add("conditional", {"GroupingIdentifier":g,"WFControlFlowMode":0,"WFCondition":4,"WFConditionalActionString":"1","WFInput":if_input(var("Debugmodus"))})
    add("notification", {"WFNotificationActionTitle":token(title), "WFNotificationActionBody":token(*body_parts)})
    add("conditional", {"GroupingIdentifier":g,"WFControlFlowMode":2})
def if_count_positive(count_uid, body):
    g=u(); add("conditional", {"GroupingIdentifier":g,"WFControlFlowMode":0,"WFCondition":2,"WFNumberValue":"0","WFInput":if_input(count_uid)}); body(); add("conditional", {"GroupingIdentifier":g,"WFControlFlowMode":2})
def if_count_positive_else(count_uid, true_body, false_body):
    note("- Bedingung prüft, ob die gezählte Liste Einträge enthält.\n- Danach wird zwischen erledigt und offen verzweigt.")
    g=u(); add("conditional", {"GroupingIdentifier":g,"WFControlFlowMode":0,"WFCondition":2,"WFNumberValue":"0","WFInput":if_input(count_uid)}); true_body(); add("conditional", {"GroupingIdentifier":g,"WFControlFlowMode":1}); false_body(); add("conditional", {"GroupingIdentifier":g,"WFControlFlowMode":2})
def stop_if_no_visible_activities(source, label):
    item_count = count(source, f"{label} Anzahl")
    note("- Die Vorgangsliste wird vor der Auswahl auf sichtbare Einträge geprüft.\n- Ohne Eintrag erscheint nur ein Hinweis und der Kurzbefehl endet.")
    if_count_positive_else(out(item_count, f"{label} Anzahl"), lambda: None, lambda: stop_with_alert("Keine sichtbaren Vorgänge", "Es sind keine sichtbaren Vorgänge vorhanden.\n\nDer Kurzbefehl wird beendet."))
def completion(user_ref, cmid_ref, state, label):
    status = _url("core_completion_get_activities_completion_status", "", f"{label} Status URL")
    actions[-1]["WFWorkflowActionParameters"]["WFTextActionText"] = token(var("REST-Endpunkt"),"?wstoken=",var("Moodle-Token"),"&wsfunction=core_completion_get_activities_completion_status&moodlewsrestformat=json&courseid=",var("Kurs-ID"),"&userid=",user_ref)
    download(status, f"{label} Status Antwort")
    override = _url("core_completion_override_activity_completion_status", "", f"{label} Override URL")
    actions[-1]["WFWorkflowActionParameters"]["WFTextActionText"] = token(var("REST-Endpunkt"),"?wstoken=",var("Moodle-Token"),"&wsfunction=core_completion_override_activity_completion_status&moodlewsrestformat=json&userid=",user_ref,"&cmid=",cmid_ref,"&newstate=",state)
    download(override, f"{label} Override Antwort")
def course_update(action, ids_ref, label, target_section_ref=None):
    url = _url("core_courseformat_update_course", "", f"{label} URL")
    if target_section_ref:
        actions[-1]["WFWorkflowActionParameters"]["WFTextActionText"] = token(var("REST-Endpunkt"),"?wstoken=",var("Moodle-Token"),"&wsfunction=core_courseformat_update_course&moodlewsrestformat=json&courseid=",var("Kurs-ID"),"&action=",action,"&ids%5B0%5D=",ids_ref,"&targetsectionid=",target_section_ref)
    else:
        actions[-1]["WFWorkflowActionParameters"]["WFTextActionText"] = token(var("REST-Endpunkt"),"?wstoken=",var("Moodle-Token"),"&wsfunction=core_courseformat_update_course&moodlewsrestformat=json&courseid=",var("Kurs-ID"),"&action=",action,"&ids%5B0%5D=",ids_ref)
    return download(url, f"{label} Antwort")
def rename_activity(cmid_ref, title_ref, label):
    url = _url("core_update_inplace_editable", "", f"{label} URL")
    actions[-1]["WFWorkflowActionParameters"]["WFTextActionText"] = token(var("REST-Endpunkt"),"?wstoken=",var("Moodle-Token"),"&wsfunction=core_update_inplace_editable&moodlewsrestformat=json&component=core_course&itemtype=activityname&itemid=",cmid_ref,"&value=",title_ref)
    return download(url, f"{label} Antwort")
def completion_status_done(user_ref, cmid_ref, label, include_error_count=False, status_repeat_item="Repeat Item 2"):
    debug_notify("07 Statusabruf gestartet", "course=", var("Kurs-ID"), " userid=", user_ref, " cmid=", cmid_ref)
    empty = text("keine", f"{label} Statuszeilen leer")
    setvar(out(empty, f"{label} Statuszeilen leer"), f"{label} Statuszeilen")
    status = _url("core_completion_get_activities_completion_status", "", f"{label} Status URL")
    actions[-1]["WFWorkflowActionParameters"]["WFTextActionText"] = token(var("REST-Endpunkt"),"?wstoken=",var("Moodle-Token"),"&wsfunction=core_completion_get_activities_completion_status&moodlewsrestformat=json&courseid=",var("Kurs-ID"),"&userid=",user_ref)
    response = download(status, f"{label} Status Antwort")
    debug_notify("08 Statusantwort erhalten", "antwort=", out(response, f"{label} Status Antwort"))
    error_count = None
    if include_error_count:
        response_text=text(FFFC, f"{label} Statusprüfung Text")
        actions[-1]["WFWorkflowActionParameters"]["WFTextActionText"] = token(out(response, f"{label} Status Antwort"))
        error_match=u(); add("text.match", {"WFMatchTextPattern": r'"exception"|"errorcode"|invalidparameter|dml_missing_record_exception', "text": token(out(response_text, f"{label} Statusprüfung Text"))}, error_match, f"{label} Statusfehler Treffer")
        error_count=count(out(error_match, f"{label} Statusfehler Treffer"), f"{label} Statusfehler Anzahl")
    statuses = get(out(response, f"{label} Status Antwort"), "statuses", f"{label} Statusliste")
    status_count = count(out(statuses, f"{label} Statusliste"), f"{label} Statusanzahl")
    debug_notify("09 Statusliste gelesen", "userid=", user_ref, " einträge=", out(status_count, f"{label} Statusanzahl"))
    def append_status_line():
        item_cmid=get(var(status_repeat_item),"cmid",f"{label} Eintrag CMID")
        item_state=get(var(status_repeat_item),"state",f"{label} Eintrag Status")
        line=text(FFFC+":"+FFFC, f"{label} Statuszeile"); actions[-1]["WFWorkflowActionParameters"]["WFTextActionText"] = token(out(item_cmid, f"{label} Eintrag CMID"), ":", out(item_state, f"{label} Eintrag Status"))
        debug_notify("10 Statuszeile gebaut", out(line, f"{label} Statuszeile"))
        add("appendvariable", {"WFVariableName":f"{label} Statuszeilen","WFInput":attachment(out(line, f"{label} Statuszeile"))})
    loop(out(statuses, f"{label} Statusliste"), append_status_line)
    pattern = text(FFFC+":1", f"{label} Suchzeile"); actions[-1]["WFWorkflowActionParameters"]["WFTextActionText"] = token(cmid_ref, ":1")
    debug_notify("11 Abschluss gesucht", "such=", out(pattern, f"{label} Suchzeile"), " in ", var(f"{label} Statuszeilen"))
    match = u(); add("text.match", {"WFMatchTextPattern": token(out(pattern, f"{label} Suchzeile")), "text": token(var(f"{label} Statuszeilen"))}, match, f"{label} Erledigt Treffer")
    done_count = count(out(match, f"{label} Erledigt Treffer"), f"{label} Erledigt Anzahl")
    debug_notify("12 Treffer geprüft", "such=", out(pattern, f"{label} Suchzeile"), " treffer=", out(done_count, f"{label} Erledigt Anzahl"))
    return done_count, error_count
def build_activity_status_lists(user_ref, contents_ref, label):
    status = _url("core_completion_get_activities_completion_status", "", f"{label} Status URL")
    actions[-1]["WFWorkflowActionParameters"]["WFTextActionText"] = token(var("REST-Endpunkt"),"?wstoken=",var("Moodle-Token"),"&wsfunction=core_completion_get_activities_completion_status&moodlewsrestformat=json&courseid=",var("Kurs-ID"),"&userid=",user_ref)
    response = download(status, f"{label} Status Antwort")
    statuses = get(out(response, f"{label} Status Antwort"), "statuses", f"{label} Statusliste")
    seed = text("keine", f"{label} Statuszeilen leer")
    setvar(out(seed, f"{label} Statuszeilen leer"), f"{label} Statuszeilen")
    def append_status_line():
        item_cmid=get(var("Repeat Item"),"cmid",f"{label} Eintrag CMID")
        item_state=get(var("Repeat Item"),"state",f"{label} Eintrag Status")
        line=text(FFFC+":"+FFFC, f"{label} Statuszeile"); actions[-1]["WFWorkflowActionParameters"]["WFTextActionText"] = token(out(item_cmid, f"{label} Eintrag CMID"), ":", out(item_state, f"{label} Eintrag Status"))
        add("appendvariable", {"WFVariableName":f"{label} Statuszeilen","WFInput":attachment(out(line, f"{label} Statuszeile"))})
    loop(out(statuses, f"{label} Statusliste"), append_status_line)
    def handle_activity_module():
        modname=get(var("Repeat Item 2"),"modname",f"{label} Typ")
        mod_text=text(FFFC,f"{label} Typ Text"); actions[-1]["WFWorkflowActionParameters"]["WFTextActionText"] = token(out(modname,f"{label} Typ"))
        note("- Nur Aufgabenmodule werden in die Vorgangslisten übernommen.\n- Kursinterne Hilfsmodule bleiben außen vor.")
        mod_group=u(); add("conditional", {"GroupingIdentifier":mod_group,"WFControlFlowMode":0,"WFCondition":4,"WFConditionalActionString":"assign","WFInput":if_input(out(mod_text,f"{label} Typ Text"))})
        name=get(var("Repeat Item 2"),"name",f"{label} Name")
        name_text=text(FFFC,f"{label} Name Text"); actions[-1]["WFWorkflowActionParameters"]["WFTextActionText"] = token(out(name,f"{label} Name"))
        note("- Die Vorlage wird im Schülerpfad ebenfalls ausgeblendet.\n- Der lokale Ausblendfilter wird hier nicht angewendet, damit nachträgliche Korrekturen möglich bleiben.")
        template_group=u(); add("conditional", {"GroupingIdentifier":template_group,"WFControlFlowMode":0,"WFCondition":5,"WFConditionalActionString":"Vorlage","WFInput":if_input(out(name_text,f"{label} Name Text"))})
        cmid=get(var("Repeat Item 2"),"id",f"{label} CMID")
        def append_visible_status_activity():
            pattern = text(FFFC+":1", f"{label} Suchzeile"); actions[-1]["WFWorkflowActionParameters"]["WFTextActionText"] = token(out(cmid,f"{label} CMID"), ":1")
            match = u(); add("text.match", {"WFMatchTextPattern": token(out(pattern, f"{label} Suchzeile")), "text": token(var(f"{label} Statuszeilen"))}, match, f"{label} Erledigt Treffer")
            done_count = count(out(match, f"{label} Erledigt Treffer"), f"{label} Erledigt Anzahl")
            def add_done_activity():
                done_label=text("🟩 "+FFFC+" ["+FFFC+"]",f"{label} erledigter Vorgang"); actions[-1]["WFWorkflowActionParameters"]["WFTextActionText"]=token("🟩 ",out(name,f"{label} Name")," [",out(cmid,f"{label} CMID"),"]"); add("appendvariable", {"WFVariableName":"Erledigte Vorgang Auswahltexte Schüler","WFInput":attachment(out(done_label,f"{label} erledigter Vorgang"))})
            def add_open_activity():
                open_label=text("🟥 "+FFFC+" ["+FFFC+"]",f"{label} offener Vorgang"); actions[-1]["WFWorkflowActionParameters"]["WFTextActionText"]=token("🟥 ",out(name,f"{label} Name")," [",out(cmid,f"{label} CMID"),"]"); add("appendvariable", {"WFVariableName":"Offene Vorgang Auswahltexte Schüler","WFInput":attachment(out(open_label,f"{label} offener Vorgang"))})
            if_count_positive_else(out(done_count, f"{label} Erledigt Anzahl"), add_done_activity, add_open_activity)
        append_visible_status_activity()
        add("conditional", {"GroupingIdentifier":template_group,"WFControlFlowMode":2})
        add("conditional", {"GroupingIdentifier":mod_group,"WFControlFlowMode":2})
    def handle_activity_section():
        modules=get(var("Repeat Item"),"modules",f"{label} Module")
        loop(out(modules,f"{label} Module"), handle_activity_module)
    loop(contents_ref, handle_activity_section)
def main():
    global actions
    actions = []

    note("MoKA – Moodle-Kurzbefehl für Abhaklisten: Vorgänge auswählen, Schülerabschlüsse setzen oder entfernen und bei Bedarf direkt aus einer Vorlage einen neuen Vorgang anlegen.\n- 🟥 ist offen, 🟩 ist erledigt.\n- Der Eintrag ── Erledigt ── ist ein Trenner und wird ignoriert.\n- Nach dem Anlegen eines neuen Vorgangs öffnet sich direkt die Schülerauswahl zum Abhaken.")
    note("Shortcuts generated by Shortcuts Playground. May contain mistakes. Always check the shortcut's actions first.\nVor dem Unterricht einmal in Kurzbefehle prüfen.")
    note("Konfiguration: Moodle-Basis, Kurs-ID und Debugmodus bleiben in der teilbaren Vorlage sichtbar. Der persönliche Moodle-Token wird beim ersten Start in .env.moka.txt abgelegt und gehört nicht in den Kurzbefehl.")
    note("Moodle-Basis/Moodle-Domain im folgenden \"Text\"-Feld eintragen, ohne \"https://\".\nBeispiel: moodle.example.de")
    base=text("MOODLE-BASIS", "Moodle-Basis")
    note("Numerische Moodle-Kurs-ID im folgenden \"Text\"-Feld eintragen. Sie steht in der Kurs-URL hinter id=, zum Beispiel in /course/view.php?id=18.")
    course=text("123", "Kurs-ID")
    note("Debugmodus im folgenden \"Text\"-Feld eintragen: 0 ist aus, 1 zeigt Benachrichtigungen zum Ablauf. Für den Unterricht auf 0 lassen; für Fehlersuche kurz auf 1 setzen.")
    debug=text("0", "Debugmodus")
    note("- Ab hier werden die drei Textfelder intern als Variablen übernommen.\n- In diesem Block normalerweise nichts ändern.")
    setvar(out(base,"Moodle-Basis"),"Moodle-Basis")
    setvar(out(course,"Kurs-ID"),"Kurs-ID")
    setvar(out(debug,"Debugmodus"),"Debugmodus")
    filter_filename=text(".moka-ausblendfilter-"+FFFC+".txt", "Ausblendfilter-Dateiname"); actions[-1]["WFWorkflowActionParameters"]["WFTextActionText"] = token(".moka-ausblendfilter-",var("Kurs-ID"),".txt"); setvar(out(filter_filename,"Ausblendfilter-Dateiname"),"Ausblendfilter-Dateiname")
    note("- REST-Endpunkt wird automatisch aus der Moodle-Basis gebaut.\n- Hier normalerweise nichts ändern.")
    endpoint=text("https://"+FFFC+"/webservice/rest/server.php", "REST-Endpunkt"); actions[-1]["WFWorkflowActionParameters"]["WFTextActionText"] = token("https://",var("Moodle-Basis"),"/webservice/rest/server.php"); setvar(out(endpoint,"REST-Endpunkt"),"REST-Endpunkt")
    stop_if_placeholder(var("Moodle-Basis"), "MOODLE-BASIS", "Moodle-Basis")
    stop_if_placeholder(var("Kurs-ID"), "123", "Kurs-ID")

    note("ALLOW_TOKEN_FILE\n- Der persönliche Moodle-Token wird einmal aus .env.moka.txt gelesen.\n- Die teilbare Vorlage enthält keinen Token.")
    token_file = open_file(TOKEN_FILENAME, "Moodle-Token-Datei")
    token_text = text(FFFC, "Moodle-Token-Datei Text")
    actions[-1]["WFWorkflowActionParameters"]["WFTextActionText"] = token(out(token_file, "Moodle-Token-Datei"))
    token_matches = token_match(out(token_text, "Moodle-Token-Datei Text"), "Gespeicherter Moodle-Token")
    token_match_count = count(out(token_matches, "Gespeicherter Moodle-Token Treffer"), "Gespeicherter Moodle-Token Anzahl")
    def use_saved_token():
        debug_notify("00 Token-Datei geprüft", "treffer=", out(token_match_count, "Gespeicherter Moodle-Token Anzahl"))
        saved_token = first_match(token_matches, "Gespeicherter Moodle-Token")
        setvar(out(saved_token, "Gespeicherter Moodle-Token"), "Moodle-Token")
    def set_up_token():
        note("- Die Moodle-Seite öffnet sich im Browser.\n- Nach Anmeldung den persönlichen Schlüssel kopieren und hier einfügen.\n- Ist die Seite oder der Schlüssel nicht verfügbar, muss Moodle die Berechtigung moodle/webservice:createtoken für die Lehrkraft freigeben.")
        setup_url = u(); add("url", {"WFURLActionURL": token("https://", var("Moodle-Basis"), "/user/managetoken.php")}, setup_url, "Moodle-Token-Seite")
        add("openurl", {"WFInput": attachment(out(setup_url, "Moodle-Token-Seite"))})
        add("alert", {"WFAlertActionTitle": token("Moodle-Token einrichten"), "WFAlertActionMessage": token("1. Auf der geöffneten Moodle-Seite anmelden.\n2. Einen persönlichen Schlüssel für den Abhaklisten-Webservice erzeugen oder zurücksetzen.\n3. Den Schlüssel kopieren.\n4. Zu Kurzbefehle zurückkehren und ihn einfügen.\n\nFalls keine Schlüssel-Seite erscheint, Moodle-Administration um die Berechtigung moodle/webservice:createtoken und den Abhaklisten-Webservice bitten.")})
        entered_token = ask("Persönlichen Moodle-Token einfügen", "Moodle-Token Eingabe")
        entered_matches = token_match(out(entered_token, "Moodle-Token Eingabe"), "Eingegebener Moodle-Token")
        entered_match_count = count(out(entered_matches, "Eingegebener Moodle-Token Treffer"), "Eingegebener Moodle-Token Anzahl")
        def accept_entered_token():
            debug_notify("00 Token-Eingabe geprüft", "treffer=", out(entered_match_count, "Eingegebener Moodle-Token Anzahl"))
            entered_token_value = first_match(entered_matches, "Eingegebener Moodle-Token")
            setvar(out(entered_token_value, "Eingegebener Moodle-Token"), "Moodle-Token")
            named_token_file = set_name(var("Moodle-Token"), TOKEN_FILENAME, "Moodle-Token-Datei benannt")
            save_file(out(named_token_file, "Moodle-Token-Datei benannt"), "Moodle-Token-Datei gespeichert")
        if_count_positive_else(out(entered_match_count, "Eingegebener Moodle-Token Anzahl"), accept_entered_token, lambda: stop_with_alert("Moodle-Token prüfen", "Der eingefügte Text enthält keinen plausiblen Moodle-Token.\n\nBitte den persönlichen Schlüssel vollständig kopieren und den Kurzbefehl erneut starten."))
    if_count_positive_else(out(token_match_count, "Gespeicherter Moodle-Token Anzahl"), use_saved_token, set_up_token)

    def read_contents(label="Kursinhalt"):
        contents_url=_url("core_course_get_contents", "", f"{label} URL"); actions[-1]["WFWorkflowActionParameters"]["WFTextActionText"] = token(var("REST-Endpunkt"),"?wstoken=",var("Moodle-Token"),"&wsfunction=core_course_get_contents&moodlewsrestformat=json&courseid=",var("Kurs-ID"))
        return download(contents_url, f"{label} Antwort")
    def read_students(label="Schüler"):
        users_url=_url("core_enrol_get_enrolled_users", "", f"{label} URL"); actions[-1]["WFWorkflowActionParameters"]["WFTextActionText"] = token(var("REST-Endpunkt"),"?wstoken=",var("Moodle-Token"),"&wsfunction=core_enrol_get_enrolled_users&moodlewsrestformat=json&courseid=",var("Kurs-ID"),"&options%5B0%5D%5Bname%5D=sortby&options%5B0%5D%5Bvalue%5D=lastname&options%5B1%5D%5Bname%5D=sortdirection&options%5B1%5D%5Bvalue%5D=ASC")
        return download(users_url, f"{label} Antwort")
    note("- core_course_get_contents wird für die Sichtbarkeit der Kursmodule verwendet.\n- Die versteckte Vorlage wird nicht in Auswahltexte übernommen.")
    contents=read_contents()
    contents_ref=renew_token_if_invalid(out(contents,"Kursinhalt Antwort"), "Kursinhalt", read_contents, set_up_token)
    stop_if_moodle_error(contents_ref, "Kursinhalt")
    add("detect.dictionary", {"WFInput":attachment(contents_ref)}, u(), "Kursinhalt Dictionary")
    section_count = count(contents_ref, "Kursabschnitt Anzahl")
    debug_notify("01 Kursinhalt geladen", "abschnitte=", out(section_count, "Kursabschnitt Anzahl"))
    students=read_students()
    students_ref=renew_token_if_invalid(out(students,"Schüler Antwort"), "Schüler", read_students, set_up_token)
    stop_if_moodle_error(students_ref, "Schüler")
    user_count = count(students_ref, "Nutzer Anzahl")
    debug_notify("02 Nutzer geladen", "nutzer=", out(user_count, "Nutzer Anzahl"))

    note("- Der lokale Ausblendfilter speichert nur Vorgangs-IDs in dieser Kurs-Kopie auf diesem Gerät.\n- Die Anzeige in Moodle bleibt für Schüler und Lehrkräfte unverändert.")
    hidden_activities = load_local_filter(var("Ausblendfilter-Dateiname"))
    setvar(out(hidden_activities, "Ausblendfilter gelesen"), "Lokaler Ausblendfilter")

    def make_activity():
        modname=get(var("Repeat Item 2"),"modname","Vorgang Typ")
        mod_text=text(FFFC,"Vorgang Typ Text"); actions[-1]["WFWorkflowActionParameters"]["WFTextActionText"] = token(out(modname,"Vorgang Typ"))
        debug_notify("03 Modul geprüft", "typ=", out(modname,"Vorgang Typ"))
        note("- Es werden nur Aufgabenmodule übernommen.\n- Andere Kursmodule wie Fortschrittsanzeigen bleiben aus der Vorgangsliste.")
        mod_group=u(); add("conditional", {"GroupingIdentifier":mod_group,"WFControlFlowMode":0,"WFCondition":4,"WFConditionalActionString":"assign","WFInput":if_input(out(mod_text,"Vorgang Typ Text"))})
        name=get(var("Repeat Item 2"),"name","Vorgang Name")
        name_text=text(FFFC,"Vorgang Name Text"); actions[-1]["WFWorkflowActionParameters"]["WFTextActionText"] = token(out(name,"Vorgang Name"))
        note("- Die interne Vorlage wird über ihren Namen erkannt.\n- Ihre Modul-ID wird nur für Neuer Vorgang gespeichert.")
        template_found=u(); add("conditional", {"GroupingIdentifier":template_found,"WFControlFlowMode":0,"WFCondition":4,"WFConditionalActionString":"Vorlage","WFInput":if_input(out(name_text,"Vorgang Name Text"))})
        template_cmid=get(var("Repeat Item 2"),"id","Vorlage CMID gelesen")
        setvar(out(template_cmid,"Vorlage CMID gelesen"),"Vorlage CMID")
        debug_notify("14 Vorlage gefunden", "cmid=", out(template_cmid,"Vorlage CMID gelesen"))
        add("conditional", {"GroupingIdentifier":template_found,"WFControlFlowMode":2})
        note("- Die unsichtbare Moodle-Vorlage mit dem Namen Vorlage wird nicht angeboten.")
        group=u(); add("conditional", {"GroupingIdentifier":group,"WFControlFlowMode":0,"WFCondition":5,"WFConditionalActionString":"Vorlage","WFInput":if_input(out(name_text,"Vorgang Name Text"))})
        visible=get(var("Repeat Item 2"),"visible","Vorgang Moodle-Sichtbarkeit")
        visible_text=text(FFFC,"Vorgang Moodle-Sichtbarkeit Text"); actions[-1]["WFWorkflowActionParameters"]["WFTextActionText"] = token(out(visible,"Vorgang Moodle-Sichtbarkeit"))
        note("- Nur in Moodle sichtbare Vorgänge werden in die Arbeitsliste übernommen.\n- Lokal ausgeblendete Vorgänge erscheinen nur mit 🚫 in der Aufräumkontrolle.")
        visible_group=u(); add("conditional", {"GroupingIdentifier":visible_group,"WFControlFlowMode":0,"WFCondition":4,"WFConditionalActionString":"1","WFInput":if_input(out(visible_text,"Vorgang Moodle-Sichtbarkeit Text"))})
        cmid=get(var("Repeat Item 2"),"id","Vorgang CMID")
        debug_notify("04 Vorgang übernommen", out(name,"Vorgang Name"), " [", out(cmid,"Vorgang CMID"), "]")
        hidden_count = hidden_activity_count(out(cmid, "Vorgang CMID"), "Vorgang")
        def append_hidden_activity():
            hidden_label=text("🚫 "+FFFC+" ["+FFFC+"]","Ausgeblendeter Vorgang Text"); actions[-1]["WFWorkflowActionParameters"]["WFTextActionText"]=token("🚫 ",out(name,"Vorgang Name")," [",out(cmid,"Vorgang CMID"),"]"); add("appendvariable", {"WFVariableName":"Ausgeblendete Vorgang Auswahltexte","WFInput":attachment(out(hidden_label,"Ausgeblendeter Vorgang Text"))})
        def append_visible_activity():
            label=text(FFFC+" ["+FFFC+"]","Vorgang Text"); actions[-1]["WFWorkflowActionParameters"]["WFTextActionText"]=token(out(name,"Vorgang Name")," [",out(cmid,"Vorgang CMID"),"]"); add("appendvariable", {"WFVariableName":"Vorgang Auswahltexte","WFInput":attachment(out(label,"Vorgang Text"))})
            cleanup_label=text("👁 "+FFFC+" ["+FFFC+"]","Sichtbarer Vorgang Text"); actions[-1]["WFWorkflowActionParameters"]["WFTextActionText"]=token("👁 ",out(name,"Vorgang Name")," [",out(cmid,"Vorgang CMID"),"]"); add("appendvariable", {"WFVariableName":"Sichtbare Vorgang Auswahltexte","WFInput":attachment(out(cleanup_label,"Sichtbarer Vorgang Text"))})
            open_label=text("🟥 "+FFFC+" ["+FFFC+"]","Offener Vorgang Text"); actions[-1]["WFWorkflowActionParameters"]["WFTextActionText"]=token("🟥 ",out(name,"Vorgang Name")," [",out(cmid,"Vorgang CMID"),"]"); add("appendvariable", {"WFVariableName":"Offene Vorgang Auswahltexte","WFInput":attachment(out(open_label,"Offener Vorgang Text"))})
            done_label=text("🟩 "+FFFC+" ["+FFFC+"]","Erledigter Vorgang Text"); actions[-1]["WFWorkflowActionParameters"]["WFTextActionText"]=token("🟩 ",out(name,"Vorgang Name")," [",out(cmid,"Vorgang CMID"),"]"); add("appendvariable", {"WFVariableName":"Erledigte Vorgang Auswahltexte","WFInput":attachment(out(done_label,"Erledigter Vorgang Text"))})
        if_count_positive_else(out(hidden_count, "Vorgang Ausblendfilter Anzahl"), append_hidden_activity, append_visible_activity)
        add("conditional", {"GroupingIdentifier":visible_group,"WFControlFlowMode":2})
        add("conditional", {"GroupingIdentifier":group,"WFControlFlowMode":2})
        add("conditional", {"GroupingIdentifier":mod_group,"WFControlFlowMode":2})
    def make_section_activities():
        modules=get(var("Repeat Item"),"modules","Kursabschnitt Module")
        note("- Jeder Kursabschnitt liefert seine Module.\n- Daraus werden die sichtbaren Aufgabenvorgänge aufgebaut.")
        loop(out(modules,"Kursabschnitt Module"),make_activity)
    note("- Repeat Item ist jeweils ein Kursabschnitt.\n- Die Vorgangsliste wird aus den Aufgabenmodulen im Kursinhalt aufgebaut.")
    loop(contents_ref,make_section_activities)
    def make_student():
        role_count=student_role_count(var("Repeat Item"), "Teilnehmer")
        debug_notify("05 Rolle geprüft", "student-treffer=", out(role_count,"Teilnehmer Rollen Anzahl"))
        def append_student_choice():
            name=get(var("Repeat Item"),"fullname","Schüler Name"); user=get(var("Repeat Item"),"id","Schüler ID"); label=text(FFFC+" ["+FFFC+"]","Schüler Text"); actions[-1]["WFWorkflowActionParameters"]["WFTextActionText"]=token(out(name,"Schüler Name")," [",out(user,"Schüler ID"),"]"); add("appendvariable", {"WFVariableName":"Schüler Auswahltexte","WFInput":attachment(out(label,"Schüler Text"))})
        note("- Bedingung prüft, ob im Nutzertext die Rolle student gefunden wurde.\n- Nur dann werden Name und Nutzer-ID gelesen.")
        if_count_positive(out(role_count,"Teilnehmer Rollen Anzahl"), append_student_choice)
    note("- Repeat Item ist jeweils ein eingeschriebener Nutzer.\n- Nur Nutzer mit Rolle student werden übernommen.")
    loop(students_ref,make_student)

    def run_student_check_for_activity(activity_id, activity_summary_name):
        note("- Für jeden Schüler wird der Abschlussstatus des gewählten Vorgangs gelesen.\n- Nur offene Schüler landen in der roten Liste.")
        def build_student_status_lists():
            role_count=student_role_count(var("Repeat Item"), "Statuslisten Teilnehmer")
            def sort_student_by_status():
                name=get(var("Repeat Item"),"fullname","Statuslisten Schüler Name"); user=get(var("Repeat Item"),"id","Statuslisten Schüler ID")
                debug_notify("07 Schülerstatus gestartet", out(name,"Statuslisten Schüler Name"), " userid=", out(user,"Statuslisten Schüler ID"), " cmid=", activity_id)
                done_count, _=completion_status_done(out(user,"Statuslisten Schüler ID"), activity_id, "Statusliste Schüler")
                def add_done_student():
                    debug_notify("13 Einsortierung", out(name,"Statuslisten Schüler Name"), " -> erledigt")
                    done_label=text("🟩 "+FFFC+" ["+FFFC+"]","Erledigter Schüler Text"); actions[-1]["WFWorkflowActionParameters"]["WFTextActionText"]=token("🟩 ",out(name,"Statuslisten Schüler Name")," [",out(user,"Statuslisten Schüler ID"),"]"); add("appendvariable", {"WFVariableName":"Erledigte Schüler Auswahltexte","WFInput":attachment(out(done_label,"Erledigter Schüler Text"))})
                def add_open_student():
                    debug_notify("13 Einsortierung", out(name,"Statuslisten Schüler Name"), " -> offen")
                    open_label=text("🟥 "+FFFC+" ["+FFFC+"]","Offener Schüler Text"); actions[-1]["WFWorkflowActionParameters"]["WFTextActionText"]=token("🟥 ",out(name,"Statuslisten Schüler Name")," [",out(user,"Statuslisten Schüler ID"),"]"); add("appendvariable", {"WFVariableName":"Offene Schüler Auswahltexte","WFInput":attachment(out(open_label,"Offener Schüler Text"))})
                if_count_positive_else(out(done_count,"Statusliste Schüler Erledigt Anzahl"), add_done_student, add_open_student)
            note("- Bedingung prüft, ob im Nutzertext die Rolle student gefunden wurde.\n- Nur Schüler werden nach Abschlussstatus einsortiert.")
            if_count_positive(out(role_count,"Statuslisten Teilnehmer Rollen Anzahl"), sort_student_by_status)
        loop(students_ref,build_student_status_lists)
        note("- Offene Schüler werden als Mehrfachauswahl hinzugefügt.\n- Erledigte Schüler werden in der zweiten Auswahl nach Bestätigung entfernt.\n- 🟥 und 🟩 ersetzen nicht verfügbare Zeilenfarben.\n- Trenner wird ignoriert.")
        add_students=choose(contextual_prompt(activity_summary_name, "Offene abhaken"),var("Offene Schüler Auswahltexte"),True,"Neue Schüler-Abschlüsse")
        def add_student_completion():
            student_id=out(match_id(var("Repeat Item"),"Schüler-ID Treffer","Schüler-ID Auswahl"),"Schüler-ID Auswahl")
            completion(student_id, activity_id, "1", "Schüler hinzufügen")
            clean=summary_name(var("Repeat Item"),"Aktivierter Schüler Zusammenfassung")
            add("appendvariable", {"WFVariableName":"Aktivierte Schüler Zusammenfassung","WFInput":attachment(out(clean,"Aktivierter Schüler Zusammenfassung"))})
            add("appendvariable", {"WFVariableName":"Änderungen Zusammenfassung","WFInput":attachment(out(clean,"Aktivierter Schüler Zusammenfassung"))})
            done_item=replace_marker(var("Repeat Item"),"🟥","🟩","Neu erledigter Schüler Text")
            add("appendvariable", {"WFVariableName":"Erledigte Schüler Auswahltexte","WFInput":attachment(out(done_item,"Neu erledigter Schüler Text"))})
        note("- Repeat Item ist ein ausgewählter offener Schüler.\n- Der gewählte Vorgang bleibt die Zielaktivität.")
        loop(out(add_students,"Neue Schüler-Abschlüsse"),add_student_completion)
        remove_students=choose(contextual_prompt(activity_summary_name, "Erledigte prüfen/löschen"),var("Erledigte Schüler Auswahltexte"),True,"Zu entfernende Schüler-Abschlüsse")
        remove_student_count=count(out(remove_students,"Zu entfernende Schüler-Abschlüsse"),"Anzahl zu entfernende Schüler")
        note("- Bedingung prüft, ob mindestens ein erledigter Schüler ausgewählt wurde.\n- Ohne Auswahl wird keine Entfernen-Abfrage angezeigt.")
        def confirm_student_removal():
            note("- Die Auswahl enthält erledigte Schüler, die wieder geöffnet werden sollen.\n- Entfernen bestätigt das Schreiben von offen.")
            confirm_students=u(); add("choosefrommenu", {"GroupingIdentifier":confirm_students,"WFControlFlowMode":0,"WFMenuItems":["Entfernen","Nicht entfernen"],"WFMenuPrompt":"Abschluss entfernen für die ausgewählten Schüler?"})
            add("choosefrommenu", {"GroupingIdentifier":confirm_students,"WFControlFlowMode":1,"WFMenuItemTitle":"Entfernen"})
            def remove_student_completion():
                student_id=out(match_id(var("Repeat Item"),"Schüler-ID Entfernen Treffer","Schüler-ID Entfernen"),"Schüler-ID Entfernen")
                completion(student_id, activity_id, "0", "Schüler entfernen")
                clean=summary_name(var("Repeat Item"),"Deaktivierter Schüler Zusammenfassung")
                add("appendvariable", {"WFVariableName":"Deaktivierte Schüler Zusammenfassung","WFInput":attachment(out(clean,"Deaktivierter Schüler Zusammenfassung"))})
                add("appendvariable", {"WFVariableName":"Änderungen Zusammenfassung","WFInput":attachment(out(clean,"Deaktivierter Schüler Zusammenfassung"))})
            note("- Repeat Item ist ein ausgewählter erledigter Schüler.\n- Entfernen schreibt den Abschluss wieder offen.")
            loop(out(remove_students,"Zu entfernende Schüler-Abschlüsse"),remove_student_completion)
            add("choosefrommenu", {"GroupingIdentifier":confirm_students,"WFControlFlowMode":1,"WFMenuItemTitle":"Nicht entfernen"})
            add("choosefrommenu", {"GroupingIdentifier":confirm_students,"WFControlFlowMode":2})
        if_count_positive(out(remove_student_count,"Anzahl zu entfernende Schüler"), confirm_student_removal)
        activated_students_count=count(var("Aktivierte Schüler Zusammenfassung"),"Aktivierte Schüler Anzahl Zusammenfassung")
        deactivated_students_count=count(var("Deaktivierte Schüler Zusammenfassung"),"Deaktivierte Schüler Anzahl Zusammenfassung")
        summary_value(out(activated_students_count,"Aktivierte Schüler Anzahl Zusammenfassung"), "Aktivierte Schüler Zusammenfassung", "Aktivierte Schüler Anzeige")
        summary_value(out(deactivated_students_count,"Deaktivierte Schüler Anzahl Zusammenfassung"), "Deaktivierte Schüler Zusammenfassung", "Deaktivierte Schüler Anzeige")
        changes_count=count(var("Änderungen Zusammenfassung"),"Änderungen Anzahl Zusammenfassung")
        note("- Die Zusammenfassung erscheint auch ohne geschriebene Änderungen.\n- Dadurch ist klar, dass der Prüflauf bewusst beendet wurde.")
        if_count_positive_else(
            out(changes_count,"Änderungen Anzahl Zusammenfassung"),
            lambda: summary_alert("Zusammenfassung", "Vorgang: ", activity_summary_name, "\n\nAbgehakt (", out(activated_students_count,"Aktivierte Schüler Anzahl Zusammenfassung"), "):\n", var("Aktivierte Schüler Anzeige"), "\n\nEntfernt (", out(deactivated_students_count,"Deaktivierte Schüler Anzahl Zusammenfassung"), "):\n", var("Deaktivierte Schüler Anzeige")),
            lambda: summary_alert("Zusammenfassung", "Vorgang: ", activity_summary_name, "\n\nAbgehakt (", out(activated_students_count,"Aktivierte Schüler Anzahl Zusammenfassung"), "):\n", var("Aktivierte Schüler Anzeige"), "\n\nEntfernt (", out(deactivated_students_count,"Deaktivierte Schüler Anzahl Zusammenfassung"), "):\n", var("Deaktivierte Schüler Anzeige"), "\n\nKeine Änderung vorgenommen."),
        )

    note("- Das Startmenü führt direkt zu Vorgängen, Schülern, neuen Vorgängen oder dem lokalen Aufräumen.")
    menu=u(); add("choosefrommenu", {"GroupingIdentifier":menu,"WFControlFlowMode":0,"WFMenuItems":["Vorgänge","Schüler","Neuer Vorgang","Vorgänge aufräumen"],"WFMenuPrompt":"MoKA"})
    add("choosefrommenu", {"GroupingIdentifier":menu,"WFControlFlowMode":1,"WFMenuItemTitle":"Vorgänge"})
    stop_if_no_visible_activities(var("Vorgang Auswahltexte"), "Vorgang Auswahltexte")
    activity_choice=choose("Vorgang auswählen",var("Vorgang Auswahltexte"),False,"Vorgang Auswahl")
    activity_id=out(match_id(out(activity_choice,"Vorgang Auswahl"),"Vorgang-ID Treffer","Vorgang CMID Auswahl"),"Vorgang CMID Auswahl")
    activity_summary_name = out(summary_name(out(activity_choice,"Vorgang Auswahl"), "Vorgang Zusammenfassung Name"), "Vorgang Zusammenfassung Name")
    debug_notify("06 Vorgang gewählt", "vorgang=", out(activity_choice,"Vorgang Auswahl"), " cmid=", activity_id)
    run_student_check_for_activity(activity_id, activity_summary_name)
    add("choosefrommenu", {"GroupingIdentifier":menu,"WFControlFlowMode":1,"WFMenuItemTitle":"Schüler"})
    student_choice=choose("Schüler auswählen",var("Schüler Auswahltexte"),False,"Schüler Auswahl")
    student_choice_id=out(match_id(out(student_choice,"Schüler Auswahl"),"Schüler-Auswahl-ID Treffer","Schüler Auswahl ID"),"Schüler Auswahl ID")
    student_summary_name=out(summary_name(out(student_choice,"Schüler Auswahl"),"Schüler Zusammenfassung Name"),"Schüler Zusammenfassung Name")
    build_activity_status_lists(student_choice_id, contents_ref, "Vorgangliste Schüler")
    add_activities=choose(contextual_prompt(student_summary_name, "Offene abhaken"),var("Offene Vorgang Auswahltexte Schüler"),True,"Neue Vorgangs-Abschlüsse")
    def add_activity_completion():
        cmid=out(match_id(var("Repeat Item"),"Vorgang-ID Hinzufügen Treffer","Vorgang-ID Hinzufügen"),"Vorgang-ID Hinzufügen")
        completion(student_choice_id, cmid, "1", "Vorgang hinzufügen")
        clean=summary_name(var("Repeat Item"),"Aktivierter Vorgang Zusammenfassung")
        add("appendvariable", {"WFVariableName":"Aktivierte Vorgänge Zusammenfassung","WFInput":attachment(out(clean,"Aktivierter Vorgang Zusammenfassung"))})
        add("appendvariable", {"WFVariableName":"Änderungen Zusammenfassung","WFInput":attachment(out(clean,"Aktivierter Vorgang Zusammenfassung"))})
        done_item=replace_marker(var("Repeat Item"),"🟥","🟩","Neu erledigter Vorgang Text")
        add("appendvariable", {"WFVariableName":"Erledigte Vorgang Auswahltexte Schüler","WFInput":attachment(out(done_item,"Neu erledigter Vorgang Text"))})
    note("- Repeat Item ist ein ausgewählter offener Vorgang.\n- Der gewählte Schüler bleibt der Zielnutzer.")
    loop(out(add_activities,"Neue Vorgangs-Abschlüsse"),add_activity_completion)
    remove_activities=choose(contextual_prompt(student_summary_name, "Erledigte prüfen/löschen"),var("Erledigte Vorgang Auswahltexte Schüler"),True,"Zu entfernende Vorgangs-Abschlüsse")
    remove_activity_count=count(out(remove_activities,"Zu entfernende Vorgangs-Abschlüsse"),"Anzahl zu entfernende Vorgänge")
    note("- Bedingung prüft, ob mindestens ein erledigter Vorgang ausgewählt wurde.\n- Ohne Auswahl wird keine Entfernen-Abfrage angezeigt.")
    def confirm_activity_removal():
        note("- Die Auswahl enthält erledigte Vorgänge, die wieder geöffnet werden sollen.\n- Entfernen bestätigt das Schreiben von offen.")
        confirm_activities=u(); add("choosefrommenu", {"GroupingIdentifier":confirm_activities,"WFControlFlowMode":0,"WFMenuItems":["Entfernen","Nicht entfernen"],"WFMenuPrompt":"Abschluss entfernen für die ausgewählten Vorgänge?"})
        add("choosefrommenu", {"GroupingIdentifier":confirm_activities,"WFControlFlowMode":1,"WFMenuItemTitle":"Entfernen"})
        def remove_activity_completion():
            cmid=out(match_id(var("Repeat Item"),"Vorgang-ID Entfernen Treffer","Vorgang-ID Entfernen"),"Vorgang-ID Entfernen")
            completion(student_choice_id, cmid, "0", "Vorgang entfernen")
            clean=summary_name(var("Repeat Item"),"Deaktivierter Vorgang Zusammenfassung")
            add("appendvariable", {"WFVariableName":"Deaktivierte Vorgänge Zusammenfassung","WFInput":attachment(out(clean,"Deaktivierter Vorgang Zusammenfassung"))})
            add("appendvariable", {"WFVariableName":"Änderungen Zusammenfassung","WFInput":attachment(out(clean,"Deaktivierter Vorgang Zusammenfassung"))})
        note("- Repeat Item ist ein ausgewählter erledigter Vorgang.\n- Entfernen schreibt den Abschluss wieder offen.")
        loop(out(remove_activities,"Zu entfernende Vorgangs-Abschlüsse"),remove_activity_completion)
        add("choosefrommenu", {"GroupingIdentifier":confirm_activities,"WFControlFlowMode":1,"WFMenuItemTitle":"Nicht entfernen"})
        add("choosefrommenu", {"GroupingIdentifier":confirm_activities,"WFControlFlowMode":2})
    if_count_positive(out(remove_activity_count,"Anzahl zu entfernende Vorgänge"), confirm_activity_removal)
    activated_activities_count=count(var("Aktivierte Vorgänge Zusammenfassung"),"Aktivierte Vorgänge Anzahl Zusammenfassung")
    deactivated_activities_count=count(var("Deaktivierte Vorgänge Zusammenfassung"),"Deaktivierte Vorgänge Anzahl Zusammenfassung")
    summary_value(out(activated_activities_count,"Aktivierte Vorgänge Anzahl Zusammenfassung"), "Aktivierte Vorgänge Zusammenfassung", "Aktivierte Vorgänge Anzeige")
    summary_value(out(deactivated_activities_count,"Deaktivierte Vorgänge Anzahl Zusammenfassung"), "Deaktivierte Vorgänge Zusammenfassung", "Deaktivierte Vorgänge Anzeige")
    changes_count=count(var("Änderungen Zusammenfassung"),"Änderungen Anzahl Zusammenfassung")
    note("- Die Zusammenfassung erscheint auch ohne geschriebene Änderungen.\n- Dadurch ist klar, dass der Prüflauf bewusst beendet wurde.")
    if_count_positive_else(
        out(changes_count,"Änderungen Anzahl Zusammenfassung"),
        lambda: summary_alert("Zusammenfassung", "Schüler: ", student_summary_name, "\n\nAbgehakt:\n", var("Aktivierte Vorgänge Anzeige"), "\n\nEntfernt:\n", var("Deaktivierte Vorgänge Anzeige")),
        lambda: summary_alert("Zusammenfassung", "Schüler: ", student_summary_name, "\n\nAbgehakt:\n", var("Aktivierte Vorgänge Anzeige"), "\n\nEntfernt:\n", var("Deaktivierte Vorgänge Anzeige"), "\n\nKeine Änderung vorgenommen."),
    )
    add("choosefrommenu", {"GroupingIdentifier":menu,"WFControlFlowMode":1,"WFMenuItemTitle":"Neuer Vorgang"})
    new_title=ask("Titel für neuen Vorgang", "Neuer Vorgang Titel")
    moodle_title=replace_text(out(new_title, "Neuer Vorgang Titel"), r"[\r\n]+", " ", "Neuer Vorgang Titel für Moodle", regex=True)
    debug_notify("15 Titel eingegeben", out(new_title, "Neuer Vorgang Titel"))
    state_url=_url("core_courseformat_get_state", "", "Kurszustand URL"); actions[-1]["WFWorkflowActionParameters"]["WFTextActionText"] = token(var("REST-Endpunkt"),"?wstoken=",var("Moodle-Token"),"&wsfunction=core_courseformat_get_state&moodlewsrestformat=json&courseid=",var("Kurs-ID"))
    state_response=download(state_url,"Kurszustand Antwort")
    target_section_id=out(match_group(out(state_response,"Kurszustand Antwort"), r'"id":"(\d+)"[^}]*"current":true', "Hervorgehobener Abschnitt Treffer", "Hervorgehobener Abschnitt ID"), "Hervorgehobener Abschnitt ID")
    debug_notify("16 Hervorgehobener Abschnitt", "id=", target_section_id)
    debug_notify("17 Vorlage wird kopiert", "vorlage=", var("Vorlage CMID"), " zielabschnitt=", target_section_id)
    duplicate_response=course_update("cm_duplicate", var("Vorlage CMID"), "Vorlage duplizieren", target_section_id)
    debug_notify("18 Kopierantwort erhalten", out(duplicate_response,"Vorlage duplizieren Antwort"))
    refreshed_url=_url("core_course_get_contents", "", "Kursinhalt Nach Kopie URL"); actions[-1]["WFWorkflowActionParameters"]["WFTextActionText"] = token(var("REST-Endpunkt"),"?wstoken=",var("Moodle-Token"),"&wsfunction=core_course_get_contents&moodlewsrestformat=json&courseid=",var("Kurs-ID"))
    refreshed=download(refreshed_url,"Kursinhalt Nach Kopie Antwort")
    refreshed_count=count(out(refreshed,"Kursinhalt Nach Kopie Antwort"),"Kursabschnitte nach Kopie")
    debug_notify("19 Kursinhalt nach Kopie geladen", "abschnitte=", out(refreshed_count,"Kursabschnitte nach Kopie"))
    seed_new_cmid=text("0", "Neuer Vorgang CMID Start")
    setvar(out(seed_new_cmid,"Neuer Vorgang CMID Start"), "Neuer Vorgang CMID")
    def find_new_activity_section():
        section_id=get(var("Repeat Item"),"id","Neuer Vorgang Abschnitt ID")
        section_text=text(FFFC,"Neuer Vorgang Abschnitt ID Text"); actions[-1]["WFWorkflowActionParameters"]["WFTextActionText"] = token(out(section_id,"Neuer Vorgang Abschnitt ID"))
        section_match=u(); add("text.match", {"WFMatchTextPattern": token(target_section_id), "text": token(out(section_text,"Neuer Vorgang Abschnitt ID Text"))}, section_match, "Neuer Vorgang Zielabschnitt Treffer")
        section_match_count=count(out(section_match,"Neuer Vorgang Zielabschnitt Treffer"),"Neuer Vorgang Zielabschnitt Anzahl")
        def find_new_activity_module():
            modname=get(var("Repeat Item 2"),"modname","Neuer Vorgang Typ")
            mod_text=text(FFFC,"Neuer Vorgang Typ Text"); actions[-1]["WFWorkflowActionParameters"]["WFTextActionText"] = token(out(modname,"Neuer Vorgang Typ"))
            note("- Nur Aufgabenmodule können Kopien der Vorgangsvorlage sein.\n- Andere Module im Zielabschnitt werden übersprungen.")
            mod_group=u(); add("conditional", {"GroupingIdentifier":mod_group,"WFControlFlowMode":0,"WFCondition":4,"WFConditionalActionString":"assign","WFInput":if_input(out(mod_text,"Neuer Vorgang Typ Text"))})
            name=get(var("Repeat Item 2"),"name","Neuer Vorgang Kopiename")
            name_text=text(FFFC,"Neuer Vorgang Kopiename Text"); actions[-1]["WFWorkflowActionParameters"]["WFTextActionText"] = token(out(name,"Neuer Vorgang Kopiename"))
            note("- Die frisch kopierte Aktivität trägt noch den Vorlagennamen.\n- Ihre Modul-ID wird für Umbenennen und Sichtbarkeit gespeichert.")
            copy_group=u(); add("conditional", {"GroupingIdentifier":copy_group,"WFControlFlowMode":0,"WFCondition":99,"WFConditionalActionString":"Vorlage","WFInput":if_input(out(name_text,"Neuer Vorgang Kopiename Text"))})
            cmid=get(var("Repeat Item 2"),"id","Neuer Vorgang CMID gelesen")
            setvar(out(cmid,"Neuer Vorgang CMID gelesen"),"Neuer Vorgang CMID")
            debug_notify("20 Neue Kopie gefunden", out(name,"Neuer Vorgang Kopiename"), " cmid=", out(cmid,"Neuer Vorgang CMID gelesen"))
            add("conditional", {"GroupingIdentifier":copy_group,"WFControlFlowMode":2})
            add("conditional", {"GroupingIdentifier":mod_group,"WFControlFlowMode":2})
        modules=get(var("Repeat Item"),"modules","Neuer Vorgang Module")
        note("- Nur der gewählte Zielabschnitt wird nach der neuen Kopie durchsucht.\n- Die Abschnitts-ID kommt aus der vorherigen Auswahl.")
        if_count_positive(out(section_match_count,"Neuer Vorgang Zielabschnitt Anzahl"), lambda: loop(out(modules,"Neuer Vorgang Module"), find_new_activity_module))
    loop(out(refreshed,"Kursinhalt Nach Kopie Antwort"), find_new_activity_section)
    encoded_new_title=url_encode(out(moodle_title, "Neuer Vorgang Titel für Moodle"), "Neuer Vorgang Titel URL-kodiert")
    debug_notify("21 Neuer Vorgang wird umbenannt", "cmid=", var("Neuer Vorgang CMID"), " titel=", out(new_title, "Neuer Vorgang Titel"))
    rename_response=rename_activity(var("Neuer Vorgang CMID"), out(encoded_new_title, "Neuer Vorgang Titel URL-kodiert"), "Neuer Vorgang umbenennen")
    debug_notify("22 Umbenennen bestätigt", out(rename_response,"Neuer Vorgang umbenennen Antwort"))
    show_response=course_update("cm_show", var("Neuer Vorgang CMID"), "Neuer Vorgang sichtbar schalten")
    debug_notify("23 Sichtbar schalten bestätigt", out(show_response,"Neuer Vorgang sichtbar schalten Antwort"))
    summary_alert("Zusammenfassung", "Vorgang angelegt:\n", out(new_title, "Neuer Vorgang Titel"), "\n\nCMID: ", var("Neuer Vorgang CMID"), "\n\nJetzt Schüler abhaken.")
    run_student_check_for_activity(var("Neuer Vorgang CMID"), out(new_title, "Neuer Vorgang Titel"))
    add("choosefrommenu", {"GroupingIdentifier":menu,"WFControlFlowMode":1,"WFMenuItemTitle":"Vorgänge aufräumen"})
    note("- Dieser Bereich ändert nur den lokalen Ausblendfilter.\n- Die Anzeige in Moodle bleibt für Schüler und Lehrkräfte unverändert.")
    def hide_selected_activity(newly_hidden_name=None, item_ref=None):
        activity_ref = item_ref or var("Repeat Item")
        cmid=out(match_id(activity_ref,"Auszublendende Vorgang-ID Treffer","Auszublendende Vorgang-ID"),"Auszublendende Vorgang-ID")
        hidden_id=text("["+FFFC+"]","Auszublendende Vorgang-ID Text"); actions[-1]["WFWorkflowActionParameters"]["WFTextActionText"] = token("[",cmid,"]")
        add("appendvariable", {"WFVariableName":"Lokaler Ausblendfilter","WFInput":attachment(out(hidden_id,"Auszublendende Vorgang-ID Text"))})
        hidden_label=replace_marker(activity_ref,"👁","🚫","Neu ausgeblendeter Vorgang Text")
        add("appendvariable", {"WFVariableName":"Ausgeblendete Vorgang Auswahltexte","WFInput":attachment(out(hidden_label,"Neu ausgeblendeter Vorgang Text"))})
        hidden_summary=cleanup_summary_name(activity_ref,"Lokal ausgeblendeter Vorgang Zusammenfassung")
        add("appendvariable", {"WFVariableName":"Lokal ausgeblendete Vorgänge","WFInput":attachment(out(hidden_summary,"Lokal ausgeblendeter Vorgang Zusammenfassung"))})
        if newly_hidden_name:
            add("appendvariable", {"WFVariableName":newly_hidden_name,"WFInput":attachment(out(hidden_label,"Neu ausgeblendeter Vorgang Text"))})
    def restore_selected_activity(restored_name=None):
        cmid=out(match_id(var("Repeat Item"),"Wieder einzublendende Vorgang-ID Treffer","Wieder einzublendende Vorgang-ID"),"Wieder einzublendende Vorgang-ID")
        restored_filter=replace_text(var("Lokaler Ausblendfilter"),r"\["+FFFC+r"\]","","Ausblendfilter nach Wiederherstellung",regex=True); actions[-1]["WFWorkflowActionParameters"]["WFReplaceTextFind"] = token(r"\[",cmid,r"\]")
        setvar(out(restored_filter,"Ausblendfilter nach Wiederherstellung"),"Lokaler Ausblendfilter")
        restored_summary=cleanup_summary_name(var("Repeat Item"),"Lokal wieder eingeblendeter Vorgang Zusammenfassung")
        add("appendvariable", {"WFVariableName":"Lokal wieder eingeblendete Vorgänge","WFInput":attachment(out(restored_summary,"Lokal wieder eingeblendeter Vorgang Zusammenfassung"))})
        if restored_name:
            add("appendvariable", {"WFVariableName":restored_name,"WFInput":attachment(out(restored_summary,"Lokal wieder eingeblendeter Vorgang Zusammenfassung"))})
    cleanup_menu=u(); add("choosefrommenu", {"GroupingIdentifier":cleanup_menu,"WFControlFlowMode":0,"WFMenuItems":["Automatisch aufräumen","Manuell aufräumen"],"WFMenuPrompt":"Vorgänge aufräumen"})
    add("choosefrommenu", {"GroupingIdentifier":cleanup_menu,"WFControlFlowMode":1,"WFMenuItemTitle":"Automatisch aufräumen"})
    note("- Nur die aktuell sichtbaren Vorgänge werden geprüft.\n- Jeder berücksichtigte Schüler muss den Vorgang erledigt haben.")
    empty_automatically_hidden=u(); add("list", {"WFItems": []}, empty_automatically_hidden, "Automatisch neu ausgeblendete Vorgänge leer")
    setvar(out(empty_automatically_hidden,"Automatisch neu ausgeblendete Vorgänge leer"),"Automatisch neu ausgeblendete Vorgänge")
    empty_automatically_skipped=u(); add("list", {"WFItems": []}, empty_automatically_skipped, "Automatisch wegen Statusfehler übersprungene Vorgänge leer")
    setvar(out(empty_automatically_skipped,"Automatisch wegen Statusfehler übersprungene Vorgänge leer"),"Automatisch wegen Statusfehler übersprungene Vorgänge")
    empty_automatically_restored=u(); add("list", {"WFItems": []}, empty_automatically_restored, "Automatisch wieder eingeblendete Vorgänge leer")
    setvar(out(empty_automatically_restored,"Automatisch wieder eingeblendete Vorgänge leer"),"Automatisch wieder eingeblendete Vorgänge")
    automatic_visible_count=count(var("Sichtbare Vorgang Auswahltexte"),"Automatisch sichtbare Vorgänge Anzahl")
    automatic_student_count=count(var("Schüler Auswahltexte"),"Automatisch Schüler Anzahl")
    def check_visible_activities_automatically():
        def check_visible_activity():
            setvar(var("Repeat Item"), "Automatisch sichtbarer Vorgang")
            activity_summary=cleanup_summary_name(var("Automatisch sichtbarer Vorgang"),"Automatisch geprüfter Vorgang")
            cmid=out(match_id(var("Automatisch sichtbarer Vorgang"),"Automatisch Vorgang-ID Treffer","Automatisch Vorgang-ID"),"Automatisch Vorgang-ID")
            empty_open=u(); add("list", {"WFItems": []}, empty_open, "Automatisch offene Schüler leer")
            setvar(out(empty_open,"Automatisch offene Schüler leer"),"Automatisch offene Schüler")
            empty_errors=u(); add("list", {"WFItems": []}, empty_errors, "Automatisch Statusfehler leer")
            setvar(out(empty_errors,"Automatisch Statusfehler leer"),"Automatisch Statusfehler")
            empty_done=u(); add("list", {"WFItems": []}, empty_done, "Automatisch erledigte Schüler leer")
            setvar(out(empty_done,"Automatisch erledigte Schüler leer"),"Automatisch erledigte Schüler")
            def check_student():
                role_count=student_role_count(var("Repeat Item 2"), "Automatisch Teilnehmer")
                def check_student_status():
                    user=get(var("Repeat Item 2"),"id","Automatisch Schüler ID")
                    done_count, error_count=completion_status_done(out(user,"Automatisch Schüler ID"), cmid, "Automatisch Status", include_error_count=True, status_repeat_item="Repeat Item 3")
                    def add_status_error():
                        error=text("Fehler","Automatisch Statusfehler Eintrag")
                        add("appendvariable", {"WFVariableName":"Automatisch Statusfehler","WFInput":attachment(out(error,"Automatisch Statusfehler Eintrag"))})
                    def add_done_student():
                        add("appendvariable", {"WFVariableName":"Automatisch erledigte Schüler","WFInput":attachment(out(user,"Automatisch Schüler ID"))})
                    def sort_done_status():
                        if_count_positive_else(out(done_count,"Automatisch Status Erledigt Anzahl"), add_done_student, lambda: add("appendvariable", {"WFVariableName":"Automatisch offene Schüler","WFInput":attachment(out(user,"Automatisch Schüler ID"))}))
                    if_count_positive_else(out(error_count,"Automatisch Status Statusfehler Anzahl"), add_status_error, sort_done_status)
                note("- Nur eingeschriebene Schüler werden geprüft.\n- Fehlerhafte Statusantworten markieren den Vorgang als übersprungen.")
                if_count_positive(out(role_count,"Automatisch Teilnehmer Rollen Anzahl"), check_student_status)
            note("- Repeat Item 2 ist jeweils ein berücksichtigter Schüler.\n- Der Status wird für den aktuellen sichtbaren Vorgang gelesen.")
            loop(students_ref, check_student)
            error_count=count(var("Automatisch Statusfehler"),"Automatisch Statusfehler Anzahl")
            open_count=count(var("Automatisch offene Schüler"),"Automatisch offene Schüler Anzahl")
            done_count=count(var("Automatisch erledigte Schüler"),"Automatisch erledigte Schüler Anzahl")
            debug_notify("28 Automatik Vorgang geprüft", out(activity_summary,"Automatisch geprüfter Vorgang"), " cmid=", cmid, " erledigt=", out(done_count,"Automatisch erledigte Schüler Anzahl"), "/", out(automatic_student_count,"Automatisch Schüler Anzahl"), " offen=", out(open_count,"Automatisch offene Schüler Anzahl"), " fehler=", out(error_count,"Automatisch Statusfehler Anzahl"))
            def skip_activity():
                add("appendvariable", {"WFVariableName":"Automatisch wegen Statusfehler übersprungene Vorgänge","WFInput":attachment(out(activity_summary,"Automatisch geprüfter Vorgang"))})
            def hide_if_complete():
                if_count_positive_else(out(open_count,"Automatisch offene Schüler Anzahl"), lambda: None, lambda: hide_selected_activity("Automatisch neu ausgeblendete Vorgänge", var("Automatisch sichtbarer Vorgang")))
            note("- Nur ohne offene Schüler und ohne Fehler wird lokal ausgeblendet.\n- Fehlerhafte Vorgänge bleiben sichtbar und werden in der Rückmeldung genannt.")
            if_count_positive_else(out(error_count,"Automatisch Statusfehler Anzahl"), skip_activity, hide_if_complete)
        loop(var("Sichtbare Vorgang Auswahltexte"), check_visible_activity)
    def no_automatic_students():
        add("alert", {"WFAlertActionTitle":token("Automatisch aufräumen"),"WFAlertActionMessage":token("Es sind keine berücksichtigten Schüler eingeschrieben.\n\nEs wurde nichts ausgeblendet.")})
    def run_automatic_cleanup():
        if_count_positive_else(out(automatic_student_count,"Automatisch Schüler Anzahl"), check_visible_activities_automatically, no_automatic_students)
    if_count_positive_else(out(automatic_visible_count,"Automatisch sichtbare Vorgänge Anzahl"), run_automatic_cleanup, lambda: stop_with_alert("Keine sichtbaren Vorgänge","Es sind keine sichtbaren Vorgänge zum automatischen Aufräumen vorhanden."))
    automatically_hidden_count=count(var("Automatisch neu ausgeblendete Vorgänge"),"Automatisch neu ausgeblendete Vorgänge Anzahl")
    automatically_skipped_count=count(var("Automatisch wegen Statusfehler übersprungene Vorgänge"),"Automatisch wegen Statusfehler übersprungene Vorgänge Anzahl")
    already_hidden_count=count(var("Ausgeblendete Vorgang Auswahltexte"),"Bereits lokal ausgeblendete Vorgänge Anzahl")
    summary_value(out(automatically_hidden_count,"Automatisch neu ausgeblendete Vorgänge Anzahl"), "Automatisch neu ausgeblendete Vorgänge", "Automatisch neu ausgeblendete Vorgänge Anzeige")
    summary_value(out(automatically_skipped_count,"Automatisch wegen Statusfehler übersprungene Vorgänge Anzahl"), "Automatisch wegen Statusfehler übersprungene Vorgänge", "Automatisch wegen Statusfehler übersprungene Vorgänge Anzeige")
    summary_value(out(already_hidden_count,"Bereits lokal ausgeblendete Vorgänge Anzahl"), "Ausgeblendete Vorgang Auswahltexte", "Bereits lokal ausgeblendete Vorgänge Anzeige")
    def restore_automatically_hidden():
        restore_choices=choose("Automatisch neu ausgeblendete Vorgänge",var("Automatisch neu ausgeblendete Vorgänge"),True,"Automatisch wieder einzublendende Vorgänge")
        note("- Diese Kontrolle zeigt ausschließlich die in diesem Lauf neu ausgeblendeten Vorgänge.\n- Ausgewählte Einträge werden wieder lokal eingeblendet.")
        loop(out(restore_choices,"Automatisch wieder einzublendende Vorgänge"),lambda: restore_selected_activity("Automatisch wieder eingeblendete Vorgänge"))
        save_local_filter(var("Lokaler Ausblendfilter"), var("Ausblendfilter-Dateiname"))
    note("- Eine Kontrollauswahl erscheint nur für neue automatische Ausblendungen.\n- Ohne neue Ausblendung folgt direkt die Leerlauf-Rückmeldung.")
    if_count_positive(out(automatically_hidden_count,"Automatisch neu ausgeblendete Vorgänge Anzahl"), restore_automatically_hidden)
    automatically_restored_count=count(var("Automatisch wieder eingeblendete Vorgänge"),"Automatisch wieder eingeblendete Vorgänge Anzahl")
    summary_value(out(automatically_restored_count,"Automatisch wieder eingeblendete Vorgänge Anzahl"), "Automatisch wieder eingeblendete Vorgänge", "Automatisch wieder eingeblendete Vorgänge Anzeige")
    def show_automatic_result():
        add("alert", {"WFAlertActionTitle":token("Automatisch aufgeräumt"),"WFAlertActionMessage":token("Neu lokal ausgeblendet im Lauf: ",out(automatically_hidden_count,"Automatisch neu ausgeblendete Vorgänge Anzahl"),"\n",var("Automatisch neu ausgeblendete Vorgänge Anzeige"),"\n\nDirekt wieder eingeblendet: ",out(automatically_restored_count,"Automatisch wieder eingeblendete Vorgänge Anzahl"),"\n",var("Automatisch wieder eingeblendete Vorgänge Anzeige"),"\n\nBereits lokal ausgeblendet: ",out(already_hidden_count,"Bereits lokal ausgeblendete Vorgänge Anzahl"),"\n",var("Bereits lokal ausgeblendete Vorgänge Anzeige"),"\n\nWegen Statusfehler übersprungen: ",out(automatically_skipped_count,"Automatisch wegen Statusfehler übersprungene Vorgänge Anzahl"),"\n",var("Automatisch wegen Statusfehler übersprungene Vorgänge Anzeige"))})
    def show_automatic_idle():
        add("alert", {"WFAlertActionTitle":token("Keine neuen vollständig erledigten Vorgänge"),"WFAlertActionMessage":token("Es wurde nichts zusätzlich ausgeblendet.\n\nBereits lokal ausgeblendet: ",out(already_hidden_count,"Bereits lokal ausgeblendete Vorgänge Anzahl"),"\n",var("Bereits lokal ausgeblendete Vorgänge Anzeige"),"\n\nWegen Statusfehler übersprungen: ",out(automatically_skipped_count,"Automatisch wegen Statusfehler übersprungene Vorgänge Anzahl"),"\n",var("Automatisch wegen Statusfehler übersprungene Vorgänge Anzeige"))})
    if_count_positive_else(out(automatically_hidden_count,"Automatisch neu ausgeblendete Vorgänge Anzahl"), show_automatic_result, show_automatic_idle)
    add("choosefrommenu", {"GroupingIdentifier":cleanup_menu,"WFControlFlowMode":1,"WFMenuItemTitle":"Manuell aufräumen"})
    debug_notify("24 Aufräumen gestartet", "sichtbar=", var("Sichtbare Vorgang Auswahltexte"), " ausgeblendet=", var("Ausgeblendete Vorgang Auswahltexte"))
    empty_hidden_activities=u(); add("list", {"WFItems": []}, empty_hidden_activities, "Lokal ausgeblendete Vorgänge leer")
    setvar(out(empty_hidden_activities,"Lokal ausgeblendete Vorgänge leer"),"Lokal ausgeblendete Vorgänge")
    empty_restored_activities=u(); add("list", {"WFItems": []}, empty_restored_activities, "Lokal wieder eingeblendete Vorgänge leer")
    setvar(out(empty_restored_activities,"Lokal wieder eingeblendete Vorgänge leer"),"Lokal wieder eingeblendete Vorgänge")
    visible_cleanup_count=count(var("Sichtbare Vorgang Auswahltexte"),"Sichtbare Vorgang Auswahltexte Anzahl")
    def hide_visible_activities():
        hide_choices=choose("👁 Sichtbare Vorgänge",var("Sichtbare Vorgang Auswahltexte"),True,"Lokal auszublendende Vorgänge")
        hide_choice_count=count(out(hide_choices,"Lokal auszublendende Vorgänge"),"Lokal auszublendende Vorgänge Anzahl")
        debug_notify("25 Ausblend-Auswahl", "anzahl=", out(hide_choice_count,"Lokal auszublendende Vorgänge Anzahl"), " auswahl=", out(hide_choices,"Lokal auszublendende Vorgänge"))
        note("- Jede Auswahl wird sofort in den lokalen Ausblendfilter übernommen.\n- Danach erscheinen die neuen Einträge mit 🚫 zur Kontrolle.")
        loop(out(hide_choices,"Lokal auszublendende Vorgänge"),hide_selected_activity)
        save_local_filter(var("Lokaler Ausblendfilter"), var("Ausblendfilter-Dateiname"))
    def stop_if_no_hidden_activities():
        hidden_cleanup_count=count(var("Ausgeblendete Vorgang Auswahltexte"),"Ausgeblendete Vorgang Auswahltexte Anzahl")
        note("- Ohne sichtbare Vorgänge bleibt die 🚫-Kontrolle verfügbar.\n- Nur ohne sichtbare und ausgeblendete Vorgänge endet der Kurzbefehl mit einem Hinweis.")
        if_count_positive_else(out(hidden_cleanup_count,"Ausgeblendete Vorgang Auswahltexte Anzahl"),lambda: None,lambda: stop_with_alert("Keine sichtbaren Vorgänge","Es sind keine sichtbaren oder ausgeblendeten Vorgänge vorhanden.\n\nDer Kurzbefehl wird beendet."))
    if_count_positive_else(out(visible_cleanup_count,"Sichtbare Vorgang Auswahltexte Anzahl"),hide_visible_activities,stop_if_no_hidden_activities)
    restore_choices=choose("🚫 Ausgeblendete Vorgänge",var("Ausgeblendete Vorgang Auswahltexte"),True,"Lokal wieder einzublendende Vorgänge")
    restored_choice_count=count(out(restore_choices,"Lokal wieder einzublendende Vorgänge"),"Lokal wieder einzublendende Vorgänge Anzahl")
    debug_notify("26 Wiederherstell-Auswahl", "anzahl=", out(restored_choice_count,"Lokal wieder einzublendende Vorgänge Anzahl"), " auswahl=", out(restore_choices,"Lokal wieder einzublendende Vorgänge"))
    note("- Ausgewählte 🚫 Einträge werden ohne weitere Rückfrage lokal wieder eingeblendet.\n- Die Anzeige in Moodle bleibt für Schüler und Lehrkräfte unverändert.")
    loop(out(restore_choices,"Lokal wieder einzublendende Vorgänge"),restore_selected_activity)
    save_local_filter(var("Lokaler Ausblendfilter"), var("Ausblendfilter-Dateiname"))
    hidden_count=count(var("Lokal ausgeblendete Vorgänge"),"Lokal ausgeblendete Vorgänge Anzahl")
    restored_count=count(var("Lokal wieder eingeblendete Vorgänge"),"Lokal wieder eingeblendete Vorgänge Anzahl")
    summary_value(out(hidden_count,"Lokal ausgeblendete Vorgänge Anzahl"), "Lokal ausgeblendete Vorgänge", "Lokal ausgeblendete Vorgänge Anzeige")
    summary_value(out(restored_count,"Lokal wieder eingeblendete Vorgänge Anzahl"), "Lokal wieder eingeblendete Vorgänge", "Lokal wieder eingeblendete Vorgänge Anzeige")
    debug_notify("27 Aufräumen beendet", "ausgeblendet=", out(hidden_count,"Lokal ausgeblendete Vorgänge Anzahl"), " wieder=", out(restored_count,"Lokal wieder eingeblendete Vorgänge Anzahl"))
    add("alert", {"WFAlertActionTitle":token("Vorgangsliste aufgeräumt"),"WFAlertActionMessage":token("Lokal ausgeblendet: ",out(hidden_count,"Lokal ausgeblendete Vorgänge Anzahl"),"\n",var("Lokal ausgeblendete Vorgänge Anzeige"),"\n\nLokal wieder eingeblendet: ",out(restored_count,"Lokal wieder eingeblendete Vorgänge Anzahl"),"\n",var("Lokal wieder eingeblendete Vorgänge Anzeige"),"\n\nDie Anzeige in Moodle bleibt für Schüler und Lehrkräfte unverändert.")})
    add("choosefrommenu", {"GroupingIdentifier":cleanup_menu,"WFControlFlowMode":2})
    add("choosefrommenu", {"GroupingIdentifier":menu,"WFControlFlowMode":2})
    note("Für jede Auswahl liest core_completion_get_activities_completion_status den Status. Neue Abschlüsse werden mit core_completion_override_activity_completion_status und newstate=1 geschrieben. Vor newstate=0 erscheint Entfernen oder Nicht entfernen.")

    root={"WFWorkflowActions":actions,"WFWorkflowClientVersion":"2700.0.4","WFWorkflowHasOutputFallback":False,"WFWorkflowIcon":{"WFWorkflowIconGlyphNumber":61587,"WFWorkflowIconStartColor":431817727},"WFWorkflowImportQuestions":[],"WFWorkflowInputContentItemClasses":[],"WFWorkflowMinimumClientVersion":900,"WFWorkflowMinimumClientVersionString":"900","WFWorkflowName":"MoKA","WFWorkflowOutputContentItemClasses":[],"WFWorkflowTypes":[]}
    with Path(__file__).with_name("Abhaklisten.xml").open("wb") as file: plistlib.dump(root,file,fmt=plistlib.FMT_XML,sort_keys=False)
    print(f"wrote {len(actions)} actions")


if __name__ == "__main__":
    main()
