#!/usr/bin/env python3
"""Generate the course-bound Moodle checklist Shortcut for Issue #12."""
from pathlib import Path
import plistlib
import uuid

FFFC = "￼"
actions = []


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
def get(source, key, name):
    uid = u(); add("getvalueforkey", {"WFInput": attachment(source), "WFDictionaryKey": token(key), "WFGetDictionaryValueType": "Value"}, uid, name); return uid
def _url(function, extra, name):
    uid = u(); add("gettext", {"WFTextActionText": token(var("REST-Endpunkt"), "?wstoken=", var("Moodle-Token"), "&wsfunction=", function, "&moodlewsrestformat=json", extra)}, uid, name); return uid
def download(url_uid, name):
    uid = u(); add("downloadurl", {"WFURL": token(out(url_uid, name.replace(" Antwort", " URL"))), "WFHTTPMethod": "GET"}, uid, name); return uid
def choose(prompt, source, multi=False, name="Auswahl"):
    uid = u(); p={"WFChooseFromListActionPrompt": prompt, "WFInput": attachment(source)}
    if multi: p["WFChooseFromListActionSelectMultiple"] = True
    add("choosefromlist", p, uid, name); return uid
def replace_text(source, find, replace, name, regex=False):
    uid = u(); add("text.replace", {"WFInput": token(source), "WFReplaceTextFind": token(find), "WFReplaceTextReplace": replace, "WFReplaceTextRegularExpression": regex}, uid, name); return uid
def replace_marker(source, find, replace, name):
    return replace_text(source, "^" + find + " ", replace + " ", name, regex=True)
def strip_marker(source, name):
    no_open = replace_marker(source, "🟥", "", name + " ohne offen")
    return replace_marker(out(no_open, name + " ohne offen"), "🟩", "", name)
def loop(source, body):
    note("- Die folgende Liste wird Eintrag für Eintrag geprüft.\n- Passende Werte werden für die nächsten Schritte übernommen.")
    g=u(); add("repeat.each", {"GroupingIdentifier":g,"WFControlFlowMode":0,"WFInput":attachment(source)}); body(); add("repeat.each", {"GroupingIdentifier":g,"WFControlFlowMode":2},u())
def setvar(source, name): add("setvariable", {"WFVariableName":name,"WFInput":attachment(source)})
def count(source, name):
    uid = u(); add("count", {"WFInput": attachment(source), "Input": attachment(source)}, uid, name); return uid
def if_count_positive(count_uid, body):
    g=u(); add("conditional", {"GroupingIdentifier":g,"WFControlFlowMode":0,"WFCondition":2,"WFNumberValue":"0","WFInput":if_input(count_uid)}); body(); add("conditional", {"GroupingIdentifier":g,"WFControlFlowMode":2})
def if_count_positive_else(count_uid, true_body, false_body):
    note("- Bedingung prüft, ob die gezählte Liste Einträge enthält.\n- Danach wird zwischen erledigt und offen verzweigt.")
    g=u(); add("conditional", {"GroupingIdentifier":g,"WFControlFlowMode":0,"WFCondition":2,"WFNumberValue":"0","WFInput":if_input(count_uid)}); true_body(); add("conditional", {"GroupingIdentifier":g,"WFControlFlowMode":1}); false_body(); add("conditional", {"GroupingIdentifier":g,"WFControlFlowMode":2})
def if_text_equals(left_ref, right_ref, body):
    note("- Die beiden Textwerte werden verglichen.\n- Nur bei Übereinstimmung läuft der eingerückte Schritt.")
    g=u(); add("conditional", {"GroupingIdentifier":g,"WFControlFlowMode":0,"WFCondition":4,"WFConditionalActionString":token(right_ref),"WFInput":if_input(left_ref)}); body(); add("conditional", {"GroupingIdentifier":g,"WFControlFlowMode":2})
def if_number_text_equals(left_ref, right_ref, body):
    left_text=text(FFFC, "Vergleich links"); actions[-1]["WFWorkflowActionParameters"]["WFTextActionText"] = token(left_ref)
    right_text=text(FFFC, "Vergleich rechts"); actions[-1]["WFWorkflowActionParameters"]["WFTextActionText"] = token(right_ref)
    if_text_equals(out(left_text, "Vergleich links"), out(right_text, "Vergleich rechts"), body)
def completion(user_ref, cmid_ref, state, label):
    status = _url("core_completion_get_activities_completion_status", "", f"{label} Status URL")
    actions[-1]["WFWorkflowActionParameters"]["WFTextActionText"] = token(var("REST-Endpunkt"),"?wstoken=",var("Moodle-Token"),"&wsfunction=core_completion_get_activities_completion_status&moodlewsrestformat=json&courseid=",var("Kurs-ID"),"&userid=",user_ref)
    download(status, f"{label} Status Antwort")
    override = _url("core_completion_override_activity_completion_status", "", f"{label} Override URL")
    actions[-1]["WFWorkflowActionParameters"]["WFTextActionText"] = token(var("REST-Endpunkt"),"?wstoken=",var("Moodle-Token"),"&wsfunction=core_completion_override_activity_completion_status&moodlewsrestformat=json&userid=",user_ref,"&cmid=",cmid_ref,"&newstate=",state)
    download(override, f"{label} Override Antwort")
def completion_status_done(user_ref, cmid_ref, label):
    status = _url("core_completion_get_activities_completion_status", "", f"{label} Status URL")
    actions[-1]["WFWorkflowActionParameters"]["WFTextActionText"] = token(var("REST-Endpunkt"),"?wstoken=",var("Moodle-Token"),"&wsfunction=core_completion_get_activities_completion_status&moodlewsrestformat=json&courseid=",var("Kurs-ID"),"&userid=",user_ref)
    response = download(status, f"{label} Status Antwort")
    statuses = get(out(response, f"{label} Status Antwort"), "statuses", f"{label} Statusliste")
    def check_status_item():
        item_cmid=get(var("Repeat Item"),"cmid",f"{label} Eintrag CMID")
        def check_state():
            item_state=get(var("Repeat Item"),"state",f"{label} Eintrag Status")
            def mark_done():
                marker=text("erledigt", f"{label} Treffer")
                add("appendvariable", {"WFVariableName":f"{label} Trefferliste","WFInput":attachment(out(marker, f"{label} Treffer"))})
            if_number_text_equals(out(item_state, f"{label} Eintrag Status"), "1", mark_done)
        if_number_text_equals(out(item_cmid, f"{label} Eintrag CMID"), cmid_ref, check_state)
    loop(out(statuses, f"{label} Statusliste"), check_status_item)
    return count(var(f"{label} Trefferliste"), f"{label} Erledigt Anzahl")
def resolve_activity_id(choice_ref, variable_name, assignments_ref):
    def check_activity():
        name=get(var("Repeat Item"),"name",f"{variable_name} Vorgang Name")
        name_text=text(FFFC,f"{variable_name} Vorgang Name Text"); actions[-1]["WFWorkflowActionParameters"]["WFTextActionText"] = token(out(name,f"{variable_name} Vorgang Name"))
        def set_activity_id():
            cmid=get(var("Repeat Item"),"cmid",variable_name)
            setvar(out(cmid, variable_name), variable_name)
        if_text_equals(out(name_text,f"{variable_name} Vorgang Name Text"), choice_ref, set_activity_id)
    loop(assignments_ref, check_activity)
    return var(variable_name)
def resolve_student_id(choice_ref, variable_name, students_ref):
    plain_choice = strip_marker(choice_ref, variable_name + " Auswahlname")
    def check_student():
        name=get(var("Repeat Item"),"fullname",f"{variable_name} Schüler Name")
        name_text=text(FFFC,f"{variable_name} Schüler Name Text"); actions[-1]["WFWorkflowActionParameters"]["WFTextActionText"] = token(out(name,f"{variable_name} Schüler Name"))
        def set_student_id():
            user=get(var("Repeat Item"),"id",variable_name)
            setvar(out(user, variable_name), variable_name)
        if_text_equals(out(name_text,f"{variable_name} Schüler Name Text"), out(plain_choice, variable_name + " Auswahlname"), set_student_id)
    loop(students_ref, check_student)
    return var(variable_name)


def main():
    global actions
    actions = []

    note("Abhaklisten für einen Moodle-Kurs. 🟥 ist offen, 🟩 ist erledigt. Der Eintrag ── Erledigt ── ist ein Trenner und wird ignoriert.")
    note("Shortcuts generated by Shortcuts Playground. May contain mistakes. Always check the shortcut's actions first.\nVor dem Unterricht einmal in Kurzbefehle prüfen.")
    note("Konfiguration: Moodle-Basis ohne https://, persönlicher Moodle-Token und Kurs-ID.")
    base=text("MOODLE-BASIS", "Moodle-Basis"); setvar(out(base,"Moodle-Basis"),"Moodle-Basis")
    secret=text("MOODLE-TOKEN-HIER-EINTRAGEN", "Moodle-Token"); setvar(out(secret,"Moodle-Token"),"Moodle-Token")
    course=text("123", "Kurs-ID"); setvar(out(course,"Kurs-ID"),"Kurs-ID")
    endpoint=text("https://"+FFFC+"/webservice/rest/server.php", "REST-Endpunkt"); actions[-1]["WFWorkflowActionParameters"]["WFTextActionText"] = token("https://",var("Moodle-Basis"),"/webservice/rest/server.php"); setvar(out(endpoint,"REST-Endpunkt"),"REST-Endpunkt")

    note("- core_course_get_contents wird für die Sichtbarkeit der Kursmodule verwendet.\n- Die versteckte Vorlage wird nicht in Auswahltexte übernommen.")
    contents_url=_url("core_course_get_contents", "", "Kursinhalt URL"); actions[-1]["WFWorkflowActionParameters"]["WFTextActionText"] = token(var("REST-Endpunkt"),"?wstoken=",var("Moodle-Token"),"&wsfunction=core_course_get_contents&moodlewsrestformat=json&courseid=",var("Kurs-ID"))
    contents=download(contents_url,"Kursinhalt Antwort"); add("detect.dictionary", {"WFInput":attachment(out(contents,"Kursinhalt Antwort"))}, u(), "Kursinhalt Dictionary")
    assign_url=_url("mod_assign_get_assignments", "", "Vorgänge URL"); actions[-1]["WFWorkflowActionParameters"]["WFTextActionText"] = token(var("REST-Endpunkt"),"?wstoken=",var("Moodle-Token"),"&wsfunction=mod_assign_get_assignments&moodlewsrestformat=json&courseids[0]=",var("Kurs-ID"))
    assign=download(assign_url,"Vorgänge Antwort"); add("detect.dictionary", {"WFInput":attachment(out(assign,"Vorgänge Antwort"))}, u(), "Vorgänge Dictionary")
    assignments=get(out(actions[-1]["WFWorkflowActionParameters"]["UUID"],"Vorgänge Dictionary"),"courses.1.assignments","Vorgänge")
    users_url=_url("core_enrol_get_enrolled_users", "", "Schüler URL"); actions[-1]["WFWorkflowActionParameters"]["WFTextActionText"] = token(var("REST-Endpunkt"),"?wstoken=",var("Moodle-Token"),"&wsfunction=core_enrol_get_enrolled_users&moodlewsrestformat=json&courseid=",var("Kurs-ID"))
    students=download(users_url,"Schüler")

    def make_activity():
        name=get(var("Repeat Item"),"name","Vorgang Name")
        name_text=text(FFFC,"Vorgang Name Text"); actions[-1]["WFWorkflowActionParameters"]["WFTextActionText"] = token(out(name,"Vorgang Name"))
        note("- Die unsichtbare Moodle-Vorlage mit dem Namen Vorlage wird nicht angeboten.")
        group=u(); add("conditional", {"GroupingIdentifier":group,"WFControlFlowMode":0,"WFCondition":5,"WFConditionalActionString":"Vorlage","WFInput":if_input(out(name_text,"Vorgang Name Text"))})
        label=text(FFFC,"Vorgang Text"); actions[-1]["WFWorkflowActionParameters"]["WFTextActionText"]=token(out(name,"Vorgang Name")); add("appendvariable", {"WFVariableName":"Vorgang Auswahltexte","WFInput":attachment(out(label,"Vorgang Text"))})
        open_label=text("🟥 "+FFFC,"Offener Vorgang Text"); actions[-1]["WFWorkflowActionParameters"]["WFTextActionText"]=token("🟥 ",out(name,"Vorgang Name")); add("appendvariable", {"WFVariableName":"Offene Vorgang Auswahltexte","WFInput":attachment(out(open_label,"Offener Vorgang Text"))})
        done_label=text("🟩 "+FFFC,"Erledigter Vorgang Text"); actions[-1]["WFWorkflowActionParameters"]["WFTextActionText"]=token("🟩 ",out(name,"Vorgang Name")); add("appendvariable", {"WFVariableName":"Erledigte Vorgang Auswahltexte","WFInput":attachment(out(done_label,"Erledigter Vorgang Text"))})
        add("conditional", {"GroupingIdentifier":group,"WFControlFlowMode":2})
    note("- Repeat Item ist jeweils ein sichtbarer Moodle-Vorgang.\n- Angezeigt wird nur der Name; die interne Modulnummer bleibt versteckt.")
    loop(out(assignments,"Vorgänge"),make_activity)
    def make_student():
        role=get(var("Repeat Item"),"roles.1.shortname","Teilnehmerrolle")
        role_text=text(FFFC,"Teilnehmerrolle Text"); actions[-1]["WFWorkflowActionParameters"]["WFTextActionText"] = token(out(role,"Teilnehmerrolle"))
        note("- Bedingung prüft, ob Repeat Item die Kursrolle student hat.\n- Nur Schüler werden in die Auswahllisten übernommen.")
        student_group=u(); add("conditional", {"GroupingIdentifier":student_group,"WFControlFlowMode":0,"WFCondition":4,"WFConditionalActionString":"student","WFInput":if_input(out(role_text,"Teilnehmerrolle Text"))})
        name=get(var("Repeat Item"),"fullname","Schüler Name"); label=text(FFFC,"Schüler Text"); actions[-1]["WFWorkflowActionParameters"]["WFTextActionText"]=token(out(name,"Schüler Name")); add("appendvariable", {"WFVariableName":"Schüler Auswahltexte","WFInput":attachment(out(label,"Schüler Text"))})
        add("conditional", {"GroupingIdentifier":student_group,"WFControlFlowMode":2})
    note("- Repeat Item ist jeweils ein eingeschriebener Nutzer.\n- Nur Nutzer mit Rolle student werden übernommen.")
    loop(out(students,"Schüler"),make_student)

    note("- Das Startmenü führt direkt zu Vorgängen, Schülern oder dem späteren neuen Vorgang.")
    menu=u(); add("choosefrommenu", {"GroupingIdentifier":menu,"WFControlFlowMode":0,"WFMenuItems":["Vorgänge","Schüler","Neuer Vorgang"],"WFMenuPrompt":"Abhaklisten"})
    add("choosefrommenu", {"GroupingIdentifier":menu,"WFControlFlowMode":1,"WFMenuItemTitle":"Vorgänge"})
    activity_choice=choose("Vorgang auswählen",var("Vorgang Auswahltexte"),False,"Vorgang Auswahl")
    activity_id=resolve_activity_id(out(activity_choice,"Vorgang Auswahl"),"Vorgang CMID Auswahl",out(assignments,"Vorgänge"))
    note("- Für jeden Schüler wird der Abschlussstatus des gewählten Vorgangs gelesen.\n- Nur offene Schüler landen in der roten Liste.")
    def build_student_status_lists():
        role=get(var("Repeat Item"),"roles.1.shortname","Statuslisten Teilnehmerrolle")
        role_text=text(FFFC,"Statuslisten Teilnehmerrolle Text"); actions[-1]["WFWorkflowActionParameters"]["WFTextActionText"] = token(out(role,"Statuslisten Teilnehmerrolle"))
        note("- Bedingung prüft, ob Repeat Item die Kursrolle student hat.\n- Nur Schüler werden nach Abschlussstatus einsortiert.")
        student_group=u(); add("conditional", {"GroupingIdentifier":student_group,"WFControlFlowMode":0,"WFCondition":4,"WFConditionalActionString":"student","WFInput":if_input(out(role_text,"Statuslisten Teilnehmerrolle Text"))})
        name=get(var("Repeat Item"),"fullname","Statuslisten Schüler Name"); user=get(var("Repeat Item"),"id","Statuslisten Schüler ID")
        done_count=completion_status_done(out(user,"Statuslisten Schüler ID"), activity_id, "Statusliste Schüler")
        def add_done_student():
            done_label=text("🟩 "+FFFC,"Erledigter Schüler Text"); actions[-1]["WFWorkflowActionParameters"]["WFTextActionText"]=token("🟩 ",out(name,"Statuslisten Schüler Name")); add("appendvariable", {"WFVariableName":"Erledigte Schüler Auswahltexte","WFInput":attachment(out(done_label,"Erledigter Schüler Text"))})
        def add_open_student():
            open_label=text("🟥 "+FFFC,"Offener Schüler Text"); actions[-1]["WFWorkflowActionParameters"]["WFTextActionText"]=token("🟥 ",out(name,"Statuslisten Schüler Name")); add("appendvariable", {"WFVariableName":"Offene Schüler Auswahltexte","WFInput":attachment(out(open_label,"Offener Schüler Text"))})
        if_count_positive_else(out(done_count,"Statusliste Schüler Erledigt Anzahl"), add_done_student, add_open_student)
        add("conditional", {"GroupingIdentifier":student_group,"WFControlFlowMode":2})
    loop(out(students,"Schüler"),build_student_status_lists)
    note("- Offene Schüler werden als Mehrfachauswahl hinzugefügt.\n- Erledigte Schüler werden in der zweiten Auswahl nach Bestätigung entfernt.\n- 🟥 und 🟩 ersetzen nicht verfügbare Zeilenfarben.\n- Trenner wird ignoriert.")
    add_students=choose("Offene Schüler hinzufügen",var("Offene Schüler Auswahltexte"),True,"Neue Schüler-Abschlüsse")
    def add_student_completion():
        student_id=resolve_student_id(var("Repeat Item"),"Schüler-ID Auswahl",out(students,"Schüler"))
        completion(student_id, activity_id, "1", "Schüler hinzufügen")
        done_item=replace_marker(var("Repeat Item"),"🟥","🟩","Neu erledigter Schüler Text")
        add("appendvariable", {"WFVariableName":"Erledigte Schüler Auswahltexte","WFInput":attachment(out(done_item,"Neu erledigter Schüler Text"))})
    note("- Repeat Item ist ein ausgewählter offener Schüler.\n- Der gewählte Vorgang bleibt die Zielaktivität.")
    loop(out(add_students,"Neue Schüler-Abschlüsse"),add_student_completion)
    remove_students=choose("Erledigte Schüler kontrollieren/entfernen",var("Erledigte Schüler Auswahltexte"),True,"Zu entfernende Schüler-Abschlüsse")
    remove_student_count=count(out(remove_students,"Zu entfernende Schüler-Abschlüsse"),"Anzahl zu entfernende Schüler")
    note("- Bedingung prüft, ob mindestens ein erledigter Schüler ausgewählt wurde.\n- Ohne Auswahl wird keine Entfernen-Abfrage angezeigt.")
    def confirm_student_removal():
        note("- Die Auswahl enthält erledigte Schüler, die wieder geöffnet werden sollen.\n- Entfernen bestätigt das Schreiben von offen.")
        confirm_students=u(); add("choosefrommenu", {"GroupingIdentifier":confirm_students,"WFControlFlowMode":0,"WFMenuItems":["Entfernen","Nicht entfernen"],"WFMenuPrompt":"Abschluss entfernen für die ausgewählten Schüler?"})
        add("choosefrommenu", {"GroupingIdentifier":confirm_students,"WFControlFlowMode":1,"WFMenuItemTitle":"Entfernen"})
        def remove_student_completion():
            student_id=resolve_student_id(var("Repeat Item"),"Schüler-ID Entfernen",out(students,"Schüler"))
            completion(student_id, activity_id, "0", "Schüler entfernen")
        note("- Repeat Item ist ein ausgewählter erledigter Schüler.\n- Entfernen schreibt den Abschluss wieder offen.")
        loop(out(remove_students,"Zu entfernende Schüler-Abschlüsse"),remove_student_completion)
        add("choosefrommenu", {"GroupingIdentifier":confirm_students,"WFControlFlowMode":1,"WFMenuItemTitle":"Nicht entfernen"})
        add("choosefrommenu", {"GroupingIdentifier":confirm_students,"WFControlFlowMode":2})
    if_count_positive(out(remove_student_count,"Anzahl zu entfernende Schüler"), confirm_student_removal)
    add("choosefrommenu", {"GroupingIdentifier":menu,"WFControlFlowMode":1,"WFMenuItemTitle":"Schüler"})
    student_choice=choose("Schüler auswählen",var("Schüler Auswahltexte"),False,"Schüler Auswahl")
    student_choice_id=resolve_student_id(out(student_choice,"Schüler Auswahl"),"Schüler Auswahl ID",out(students,"Schüler"))
    add_activities=choose("Offene Vorgänge hinzufügen",var("Offene Vorgang Auswahltexte"),True,"Neue Vorgangs-Abschlüsse")
    def add_activity_completion():
        activity_name=strip_marker(var("Repeat Item"),"Vorgang Hinzufügen Auswahlname")
        cmid=resolve_activity_id(out(activity_name,"Vorgang Hinzufügen Auswahlname"),"Vorgang-ID Hinzufügen",out(assignments,"Vorgänge"))
        completion(student_choice_id, cmid, "1", "Vorgang hinzufügen")
        done_item=replace_marker(var("Repeat Item"),"🟥","🟩","Neu erledigter Vorgang Text")
        add("appendvariable", {"WFVariableName":"Erledigte Vorgang Auswahltexte","WFInput":attachment(out(done_item,"Neu erledigter Vorgang Text"))})
    note("- Repeat Item ist ein ausgewählter offener Vorgang.\n- Der gewählte Schüler bleibt der Zielnutzer.")
    loop(out(add_activities,"Neue Vorgangs-Abschlüsse"),add_activity_completion)
    remove_activities=choose("Erledigte Vorgänge kontrollieren/entfernen",var("Erledigte Vorgang Auswahltexte"),True,"Zu entfernende Vorgangs-Abschlüsse")
    remove_activity_count=count(out(remove_activities,"Zu entfernende Vorgangs-Abschlüsse"),"Anzahl zu entfernende Vorgänge")
    note("- Bedingung prüft, ob mindestens ein erledigter Vorgang ausgewählt wurde.\n- Ohne Auswahl wird keine Entfernen-Abfrage angezeigt.")
    def confirm_activity_removal():
        note("- Die Auswahl enthält erledigte Vorgänge, die wieder geöffnet werden sollen.\n- Entfernen bestätigt das Schreiben von offen.")
        confirm_activities=u(); add("choosefrommenu", {"GroupingIdentifier":confirm_activities,"WFControlFlowMode":0,"WFMenuItems":["Entfernen","Nicht entfernen"],"WFMenuPrompt":"Abschluss entfernen für die ausgewählten Vorgänge?"})
        add("choosefrommenu", {"GroupingIdentifier":confirm_activities,"WFControlFlowMode":1,"WFMenuItemTitle":"Entfernen"})
        def remove_activity_completion():
            activity_name=strip_marker(var("Repeat Item"),"Vorgang Entfernen Auswahlname")
            cmid=resolve_activity_id(out(activity_name,"Vorgang Entfernen Auswahlname"),"Vorgang-ID Entfernen",out(assignments,"Vorgänge"))
            completion(student_choice_id, cmid, "0", "Vorgang entfernen")
        note("- Repeat Item ist ein ausgewählter erledigter Vorgang.\n- Entfernen schreibt den Abschluss wieder offen.")
        loop(out(remove_activities,"Zu entfernende Vorgangs-Abschlüsse"),remove_activity_completion)
        add("choosefrommenu", {"GroupingIdentifier":confirm_activities,"WFControlFlowMode":1,"WFMenuItemTitle":"Nicht entfernen"})
        add("choosefrommenu", {"GroupingIdentifier":confirm_activities,"WFControlFlowMode":2})
    if_count_positive(out(remove_activity_count,"Anzahl zu entfernende Vorgänge"), confirm_activity_removal)
    add("choosefrommenu", {"GroupingIdentifier":menu,"WFControlFlowMode":1,"WFMenuItemTitle":"Neuer Vorgang"})
    add("alert", {"WFAlertActionTitle":"Neuer Vorgang","WFAlertActionMessage":"Dieser Ablauf folgt, sobald die beiden Abhakwege im Unterricht erprobt sind."})
    add("choosefrommenu", {"GroupingIdentifier":menu,"WFControlFlowMode":2})
    note("Für jede Auswahl liest core_completion_get_activities_completion_status den Status. Neue Abschlüsse werden mit core_completion_override_activity_completion_status und newstate=1 geschrieben. Vor newstate=0 erscheint Entfernen oder Nicht entfernen.")

    root={"WFWorkflowActions":actions,"WFWorkflowClientVersion":"2700.0.4","WFWorkflowHasOutputFallback":False,"WFWorkflowIcon":{"WFWorkflowIconGlyphNumber":61486,"WFWorkflowIconStartColor":431817727},"WFWorkflowImportQuestions":[],"WFWorkflowInputContentItemClasses":[],"WFWorkflowMinimumClientVersion":900,"WFWorkflowMinimumClientVersionString":"900","WFWorkflowName":"Abhaklisten – Moodle-Kurs","WFWorkflowOutputContentItemClasses":[],"WFWorkflowTypes":[]}
    with Path(__file__).with_name("Abhaklisten Kurskurzbefehl.xml").open("wb") as file: plistlib.dump(root,file,fmt=plistlib.FMT_XML,sort_keys=False)
    print(f"wrote {len(actions)} actions")


if __name__ == "__main__":
    main()
