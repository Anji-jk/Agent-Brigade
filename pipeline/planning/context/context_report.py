"""The shape of the Planner's context report: what it understood, read, found and decided.

``parse_report`` returns the report with trimmed text and plainly written paths, or raises
PlanValidationError naming every field that is wrong. What the report claims is checked
elsewhere: context_checks (is it complete?) and context_evidence (is it backed by the files?).
Nothing here knows what kind of project is being planned.
"""

from typing import Any

from pipeline.planning.plan.plan_fields import PlanValidationError

STATUSES = ("done", "partly", "not_done")
DECISIONS = ("reuse", "extend", "new")


def normal_path(value: str) -> str:
    """A project path written one way: forward slashes, no leading "./"."""
    path = value.strip().replace("\\", "/")
    while path.startswith("./"):
        path = path[2:]
    return path


class Fields:
    """Reads an agent's JSON field by field, keeping every problem instead of stopping."""

    def __init__(self) -> None:
        self.problems: list[str] = []

    def wrong(self, what: str) -> None:
        self.problems.append(what)

    def object(self, value: object, label: str) -> dict[str, Any]:
        if isinstance(value, dict):
            return value
        self.wrong(f"{label} must be an object.")
        return {}

    def items(self, value: object, label: str) -> list[Any]:
        if isinstance(value, list):
            return value
        self.wrong(f"{label} must be a list.")
        return []

    def text(self, value: object, label: str, *, required: bool = True) -> str:
        if value is None and not required:
            return ""
        if not isinstance(value, str) or (required and not value.strip()):
            self.wrong(f"{label} must be {'non-empty ' if required else ''}text.")
            return ""
        return value.strip()

    def texts(self, value: object, label: str) -> list[str]:
        return [self.text(item, f"{label} item") for item in self.items(value, label)]

    def paths(self, value: object, label: str) -> list[str]:
        return [normal_path(path) for path in self.texts(value, label)]

    def objects(self, value: object, label: str) -> list[tuple[str, dict[str, Any]]]:
        """Each entry of a list of objects, with the label that names it."""
        return [
            (f"{label}[{index}]", self.object(item, f"{label}[{index}]"))
            for index, item in enumerate(self.items(value, label))
        ]

    def choice(self, value: object, label: str, allowed: tuple[str, ...]) -> str:
        if isinstance(value, str) and value in allowed:
            return value
        self.wrong(f"{label} must be one of: {', '.join(allowed)}.")
        return ""

    def cited(self, value: object, label: str) -> list[dict[str, str]]:
        """Things said to exist: each a file and a name written in it."""
        return [
            {
                "path": normal_path(self.text(item.get("path"), f"{where}.path")),
                "name": self.text(item.get("name"), f"{where}.name"),
                **(
                    {"why_not": self.text(item["why_not"], f"{where}.why_not", required=False)}
                    if "why_not" in item
                    else {}
                ),
            }
            for where, item in self.objects(value, label)
        ]

    def done(self) -> None:
        if self.problems:
            raise PlanValidationError(" ".join(self.problems))


def _criterion(fields: Fields, raw: dict[str, Any], label: str) -> dict[str, Any]:
    number = raw.get("number")
    if not isinstance(number, int) or isinstance(number, bool) or number < 1:
        fields.wrong(f"{label}.number must be a whole number from 1.")
        number = 0
    return {
        "number": number,
        "status": fields.choice(raw.get("status"), f"{label}.status", STATUSES),
        "remaining": fields.text(raw.get("remaining"), f"{label}.remaining", required=False),
        "evidence": fields.cited(raw.get("evidence"), f"{label}.evidence"),
    }


def _action(fields: Fields, raw: dict[str, Any], label: str) -> dict[str, Any]:
    return {
        "decision": fields.choice(raw.get("decision"), f"{label}.decision", DECISIONS),
        "what": fields.text(raw.get("what"), f"{label}.what"),
        "why": fields.text(raw.get("why"), f"{label}.why"),
        "files": fields.paths(raw.get("files"), f"{label}.files"),
        "existing": fields.cited(raw.get("existing"), f"{label}.existing"),
    }


def _task(fields: Fields, raw: dict[str, Any], label: str) -> dict[str, Any]:
    return {
        "key": fields.text(raw.get("key"), f"{label}.key"),
        "criteria": [
            _criterion(fields, item, where)
            for where, item in fields.objects(raw.get("criteria"), f"{label}.criteria")
        ],
        "actions": [
            _action(fields, item, where)
            for where, item in fields.objects(raw.get("actions"), f"{label}.actions")
        ],
    }


def parse_report(raw: object) -> dict[str, Any]:
    """The report, checked for shape; PlanValidationError names every wrong field."""
    if not isinstance(raw, dict):
        raise PlanValidationError("context_report is missing: it must be an object.")
    fields, top = Fields(), "context_report"
    told = fields.object(raw.get("understanding"), f"{top}.understanding")
    report = {
        "understanding": {
            "summary": fields.text(told.get("summary"), f"{top}.understanding.summary"),
            "assumptions": fields.texts(
                told.get("assumptions", []), f"{top}.understanding.assumptions"
            ),
            "other_names": fields.texts(
                told.get("other_names", []), f"{top}.understanding.other_names"
            ),
        },
        "guide_gaps": fields.texts(raw.get("guide_gaps", []), f"{top}.guide_gaps"),
        "read": fields.paths(raw.get("read"), f"{top}.read"),
        "tasks": [
            _task(fields, item, where)
            for where, item in fields.objects(raw.get("tasks"), f"{top}.tasks")
        ],
    }
    fields.done()
    return report
