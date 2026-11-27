"""Small context reports for the report tests. Nothing here belongs to a particular project type."""


def cited(path="src/orders.rb", name="place_order", **more):
    return {"path": path, "name": name, **more}


def criterion(number=1, status="not_done", **more):
    done = status == "done"
    return {
        "number": number,
        "status": status,
        "remaining": "" if done else "All of it.",
        "evidence": [] if status == "not_done" else [cited()],
        **more,
    }


def action(decision="new", **more):
    return {
        "decision": decision,
        "what": "order export",
        "why": "Nothing exports orders.",
        "files": ["src/export.rb"],
        "existing": [] if decision == "new" else [cited()],
        **more,
    }


def entry(key="ABC-1", criteria=None, actions=None):
    return {
        "key": key,
        "criteria": [criterion()] if criteria is None else criteria,
        "actions": [action()] if actions is None else actions,
    }


def report(*entries, read=("CLAUDE.md", "src/orders.rb")):
    return {
        "understanding": {"summary": "Export orders.", "assumptions": [], "other_names": []},
        "guide_gaps": [],
        "read": list(read),
        "tasks": list(entries) or [entry()],
    }


def task(key="ABC-1", files=("src/export.rb",), read_first=()):
    return {"key": key, "files": list(files), "context": {"read_first": list(read_first)}}
