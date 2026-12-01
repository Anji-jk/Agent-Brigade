"""Reading the fields of the plan JSON, collecting everything that is wrong with them."""

import re

PRIORITIES = ("Highest", "High", "Medium", "Low", "Lowest")
LABEL_PATTERN = re.compile(r"^[A-Za-z0-9_.-]{1,50}$")
MAX_SUMMARY_CHARS = 255
MAX_DESCRIPTION_CHARS = 20_000
CRITERIA_LINE = "acceptance criteria:"


def norm(text: str) -> str:
    return " ".join(text.split()).casefold()


class Reader:
    """Reads one item of the plan JSON and collects what is wrong with it."""

    def __init__(self, problems: list[str]) -> None:
        self.problems = problems

    def text(self, item: dict, field: str, where: str, limit: int) -> str:
        value = item.get(field)
        if not isinstance(value, str) or not value.strip():
            self.problems.append(f"{where}: '{field}' is missing.")
            return ""
        value = value.strip()
        if len(value) > limit:
            self.problems.append(f"{where}: '{field}' is longer than {limit} characters.")
        return value

    def summary(self, item: dict, where: str) -> str:
        value = self.text(item, "summary", where, MAX_SUMMARY_CHARS)
        if "\n" in value:
            self.problems.append(f"{where}: the summary must be one line.")
        return value

    def new_summary(self, item: dict, where: str) -> str | None:
        if item.get("new_summary") is None:
            return None
        return self.summary({"summary": item["new_summary"]}, f"{where}, new title") or None

    def description(self, item: dict, where: str) -> str:
        value = self.text(item, "description", where, MAX_DESCRIPTION_CHARS)
        if value and CRITERIA_LINE not in value.casefold():
            self.problems.append(f"{where}: the description has no 'Acceptance criteria:' line.")
        return value

    def objects(self, item: dict, field: str, where: str) -> list[dict]:
        """A list of objects; missing means empty."""
        value = item.get(field) or []
        if not isinstance(value, list) or not all(isinstance(v, dict) for v in value):
            self.problems.append(f"{where}: '{field}' must be a list of objects.")
            return []
        return value

    def words(self, item: dict, field: str, where: str) -> tuple[str, ...]:
        """A list of non-empty strings; missing means empty."""
        value = item.get(field) or []
        if not isinstance(value, list) or not all(isinstance(v, str) and v.strip() for v in value):
            self.problems.append(f"{where}: '{field}' must be a list of text.")
            return ()
        return tuple(v.strip() for v in value)

    def key(self, value: object) -> str | None:
        return value.strip().upper() if isinstance(value, str) and value.strip() else None

    def labels(self, item: dict, where: str) -> tuple[str, ...]:
        value = item.get("labels", [])
        if not isinstance(value, list) or not all(isinstance(v, str) for v in value):
            self.problems.append(f"{where}: 'labels' must be a list of words.")
            return ()
        for label in value:
            if not LABEL_PATTERN.match(label):
                self.problems.append(
                    f"{where}: label '{label}' is not one word (letters, digits, '-', '_', '.')."
                )
        return tuple(value)

    def priority(self, item: dict, where: str) -> str | None:
        value = item.get("priority")
        if value is None:
            return None
        if value not in PRIORITIES:
            self.problems.append(
                f"{where}: priority '{value}' is not one of {', '.join(PRIORITIES)}."
            )
            return None
        return value
