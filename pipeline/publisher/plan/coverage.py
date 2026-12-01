"""The requirement's numbered points, what happens to each, and the open questions."""

from pipeline.publisher.plan.plan_model import Coverage, Plan, Point, Question
from pipeline.publisher.plan.reader import MAX_DESCRIPTION_CHARS, Reader

OUTCOMES = ("covered", "update", "new", "question")
_NEEDS = {"update": "no update", "new": "no new Story", "question": "no question"}


def points(read: Reader, data: dict) -> tuple[Point, ...]:
    return tuple(
        Point(
            read.text(item, "id", "A point", 20),
            read.text(item, "text", "A point", MAX_DESCRIPTION_CHARS),
        )
        for item in read.objects(data, "points", "The plan")
    )


def coverage(read: Reader, data: dict) -> tuple[Coverage, ...]:
    rows = []
    for item in read.objects(data, "coverage", "The plan"):
        where = f"Coverage of {item.get('point')}"
        outcome = str(item.get("outcome") or "")
        if outcome not in OUTCOMES:
            read.problems.append(
                f"{where}: outcome '{outcome}' is not one of {', '.join(OUTCOMES)}."
            )
        rows.append(
            Coverage(
                point=read.text(item, "point", where, 20),
                outcome=outcome,
                reason=read.text(item, "reason", where, MAX_DESCRIPTION_CHARS),
                items=tuple(k.upper() for k in read.words(item, "items", where)),
                closest=read.key(item.get("closest")),
            )
        )
    return tuple(rows)


def questions(read: Reader, data: dict) -> tuple[Question, ...]:
    return tuple(
        Question(
            id=read.text(item, "id", "A question", 20),
            text=read.text(item, "text", "A question", MAX_DESCRIPTION_CHARS),
            points=read.words(item, "points", "A question"),
            items=tuple(k.upper() for k in read.words(item, "items", "A question")),
        )
        for item in read.objects(data, "questions", "The plan")
    )


def check_coverage(plan: Plan, problems: list[str]) -> None:
    """Every point has an outcome, and the plan holds what each outcome promises."""
    known = {p.id for p in plan.points}
    rows = {r.point for r in plan.coverage}
    for point in plan.points:
        if point.id not in rows:
            problems.append(f"{point.id} has no coverage row.")
    carried = {
        "update": {p for u in plan.updates for p in u.points},
        "new": {p for s in plan.stories for p in s.points},
        "question": {p for q in plan.questions for p in q.points},
    }
    for row in plan.coverage:
        if row.point not in known:
            problems.append(f"{row.point} is not one of the points.")
        if row.outcome == "covered" and not row.items:
            problems.append(f"{row.point} says covered, but names no existing item.")
        if row.outcome in carried and row.point not in carried[row.outcome]:
            problems.append(f"{row.point} says {row.outcome}, but {_NEEDS[row.outcome]} lists it.")
    for part in (*plan.updates, *plan.stories, *plan.questions):
        name = getattr(part, "story", None) or getattr(part, "summary", None) or part.id
        if not part.points:
            problems.append(f"{name}: 'points' says which requirement points it is for.")
        for point in part.points:
            if point not in known:
                problems.append(f"{name}: {point} is not one of the points.")
    updated = [u.story for u in plan.updates]
    for story in sorted({s for s in updated if updated.count(s) > 1}):
        problems.append(f"{story} is updated twice; put all its changes in one update.")
