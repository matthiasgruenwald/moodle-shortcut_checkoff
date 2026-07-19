#!/usr/bin/env python3
"""Static acceptance checks for Issue #12's exported Shortcut source."""

from pathlib import Path
import plistlib
import sys


SOURCE = Path(__file__).with_name("Abhaklisten Kurskurzbefehl.xml")


def values(actions):
    for action in actions:
        yield action["WFWorkflowActionIdentifier"], action.get(
            "WFWorkflowActionParameters", {}
        )


def main() -> int:
    with SOURCE.open("rb") as source:
        workflow = plistlib.load(source)
    actions = list(values(workflow["WFWorkflowActions"]))

    identifiers = [identifier for identifier, _ in actions]
    assert "is.workflow.actions.choosefrommenu" in identifiers, "Startmenü fehlt"

    prompts = [
        parameters.get("WFChooseFromListActionPrompt", "")
        for identifier, parameters in actions
        if identifier == "is.workflow.actions.choosefromlist"
    ]
    assert "Vorgang auswählen" in prompts, "Weg Vorgänge fehlt"
    assert "Schüler auswählen" in prompts, "Weg Schüler fehlt"
    assert "Offene Schüler auswählen" in prompts, "Offene Schülerliste fehlt"
    assert "Erledigte Schüler auswählen" in prompts, "Erledigte Schülerliste fehlt"
    assert "Offene Vorgänge auswählen" in prompts, "Offene Vorgangsliste fehlt"
    assert "Erledigte Vorgänge auswählen" in prompts, "Erledigte Vorgangsliste fehlt"

    xml = SOURCE.read_text(encoding="utf-8")
    assert "core_course_get_contents" in xml, "Sichtbarkeit wird nicht gelesen"
    assert "core_completion_get_activities_completion_status" in xml, "Statusabgleich fehlt"
    assert "core_completion_override_activity_completion_status" in xml, "Änderungsschreiben fehlt"
    assert "newstate=0" in xml, "Rücknahme fehlt"
    assert "Entfernen" in xml and "Nicht entfernen" in xml, "Rücknahmebestätigung fehlt"
    assert "🟩" in xml and "🟥" in xml, "Statusmarkierung fehlt"
    assert "── Erledigt ──" in xml, "Status-Trenner fehlt"
    assert "Trenner wird ignoriert" in xml, "Trenner muss beim Schreiben ignoriert werden"
    assert "Neuer Vorgang" in xml, "Startmenü ist unvollständig"
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except AssertionError as error:
        print(f"Issue-12-Vertrag nicht erfüllt: {error}", file=sys.stderr)
        raise SystemExit(1)
