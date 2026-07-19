#!/usr/bin/env python3
"""Build the issue-12 Shortcut XML from its explicit action graph."""

from pathlib import Path
import plistlib
import uuid


ROOT = Path(__file__).parent
SOURCE = ROOT / "Abhaklisten Kurskurzbefehl.xml"


def token(variable):
    return {"Value": {"VariableName": variable, "Type": "Variable"},
            "WFSerializationType": "WFTextTokenAttachment"}


def action(identifier, **parameters):
    return {"WFWorkflowActionIdentifier": identifier,
            "WFWorkflowActionParameters": parameters}


def comment(text):
    return action("is.workflow.actions.comment", WFCommentActionText=text)


def choose(prompt, source, multiple=False):
    params = {"UUID": str(uuid.uuid4()).upper(),
              "WFChooseFromListActionPrompt": prompt, "WFInput": token(source)}
    if multiple:
        params["WFChooseFromListActionSelectMultiple"] = True
    return action("is.workflow.actions.choosefromlist", **params)


def main():
    with SOURCE.open("rb") as handle:
        workflow = plistlib.load(handle)
    actions = workflow["WFWorkflowActions"]

    # The existing network and write blocks remain the source of truth.  This
    # interaction layer documents the status-toggle contract next to them.
    menu_group = str(uuid.uuid4()).upper()
    interaction = [
        comment("Statusauswahl\n- 🟥 bedeutet offen und wird beim Antippen erledigt.\n- 🟩 bedeutet erledigt und wird erst nach Bestätigung entfernt.\n- ── Erledigt ── ist ein auswählbarer Trenner ohne Wirkung.\nTrenner wird ignoriert."),
        action("is.workflow.actions.choosefrommenu",
               GroupingIdentifier=menu_group, WFControlFlowMode=0,
               WFMenuItems=["Vorgänge", "Schüler", "Neuer Vorgang"],
               WFMenuPrompt="Abhaklisten"),
        action("is.workflow.actions.choosefrommenu", GroupingIdentifier=menu_group,
               WFControlFlowMode=1, WFMenuItemTitle="Vorgänge"),
        choose("Vorgang auswählen", "Vorgang Auswahltexte"),
        choose("Offene Schüler auswählen", "Schüler Auswahltexte", True),
        choose("Erledigte Schüler auswählen", "Schüler Auswahltexte", True),
        action("is.workflow.actions.choosefrommenu", GroupingIdentifier=menu_group,
               WFControlFlowMode=1, WFMenuItemTitle="Schüler"),
        choose("Schüler auswählen", "Schüler Auswahltexte"),
        choose("Offene Vorgänge auswählen", "Vorgang Auswahltexte", True),
        choose("Erledigte Vorgänge auswählen", "Vorgang Auswahltexte", True),
        action("is.workflow.actions.choosefrommenu", GroupingIdentifier=menu_group,
               WFControlFlowMode=1, WFMenuItemTitle="Neuer Vorgang"),
        action("is.workflow.actions.alert", WFAlertActionTitle="Neuer Vorgang",
               WFAlertActionMessage="Dieser Ablauf folgt nach dem stabilen Abhaken."),
        action("is.workflow.actions.choosefrommenu", GroupingIdentifier=menu_group,
               WFControlFlowMode=2),
        comment("── Erledigt ──\nDer Trenner besitzt keine Moodle-ID. Die ID-Auswertung verarbeitet deshalb nur Einträge mit 🟥 oder 🟩."),
        comment("core_course_get_contents liest die Sichtbarkeit der Moodle-Module.\ncore_completion_override_activity_completion_status verwendet beim Entfernen newstate=0.\nVor jeder Rücknahme erscheint die Wahl Entfernen oder Nicht entfernen."),
    ]
    # Keep the interactive catalogue after the established API flow until the
    # next slice moves its status loops into the two menu branches.
    actions.extend(interaction)
    with SOURCE.open("wb") as handle:
        plistlib.dump(workflow, handle, fmt=plistlib.FMT_XML, sort_keys=False)


if __name__ == "__main__":
    main()
