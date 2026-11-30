import json
import os

import pytest

from pipeline.planning.context.context_evidence import check_context_report, opened_files
from pipeline.planning.plan.plan_fields import PlanValidationError
from tests.pipeline.planning.report_samples import action, cited, criterion, entry, report, task

READ = ["CLAUDE.md", "src/orders.rb"]


def project(tmp_path, guide=True):
    root = tmp_path / "shop"
    files = {"src/orders.rb": "def Place_Order; end", "notes.txt": "n", ".env": "SECRET=1"}
    if guide:
        files["CLAUDE.md"] = "guide"
    for name, text in files.items():
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        (root / name).write_text(text, encoding="utf-8")
    (root / "logo.bin").write_bytes(b"\x00\x01\x02")
    return root


def events(tmp_path, *calls):
    """An event stream with a Read call and its result for each (path, failed)."""
    lines = []
    for number, (path, failed) in enumerate(calls):
        use = {"type": "tool_use", "id": f"t{number}", "name": "Read"}
        use["input"] = {"file_path": str(path)}
        result = {"type": "tool_result", "tool_use_id": f"t{number}", "is_error": failed}
        lines.append({"type": "assistant", "message": {"content": [use]}})
        lines.append({"type": "user", "message": {"content": [result]}})
    stream = tmp_path / "events.jsonl"
    stream.write_text("not json\n" + "\n".join(json.dumps(x) for x in lines), encoding="utf-8")
    return stream


def opened(tmp_path, root, *names):
    return opened_files(events(tmp_path, *[(root / name, False) for name in names]), root)


def check(tmp_path, root, the_report, tasks=None, names=tuple(READ)):
    return check_context_report(
        the_report,
        [task()] if tasks is None else tasks,
        {"ABC-1": 1},
        root,
        opened(tmp_path, root, *names),
    )


def refused(tmp_path, root, the_report, **more):
    with pytest.raises(PlanValidationError) as caught:
        check(tmp_path, root, the_report, **more)
    return str(caught.value)


def test_a_report_backed_by_reads_passes_and_notes_the_guide(tmp_path):
    root = project(tmp_path)
    found = check(tmp_path, root, report(entry(criteria=[criterion(status="partly")])))
    assert found["guide_found"] is True and found["read"] == READ


def test_only_successful_reads_inside_the_project_count(tmp_path):
    root = project(tmp_path)
    outside = tmp_path / "elsewhere.txt"
    stream = events(
        tmp_path, (root / "CLAUDE.md", False), (root / "notes.txt", True), (outside, False)
    )
    assert len(opened_files(stream, root)) == 1


def test_no_event_stream_means_nothing_was_opened(tmp_path):
    assert opened_files(tmp_path / "missing.jsonl", tmp_path) == set()


def test_a_file_listed_but_never_opened_is_refused(tmp_path):
    root = project(tmp_path)
    found = refused(tmp_path, root, report(read=[*READ, "notes.txt"]))
    assert "notes.txt is in read but was not opened with Read" in found


@pytest.mark.skipif(os.name != "nt", reason="letter case matters outside Windows")
def test_another_letter_case_is_the_same_file_on_windows(tmp_path):
    root = project(tmp_path)
    check(tmp_path, root, report(read=["claude.md", "SRC\\Orders.rb", "CLAUDE.md"]))


@pytest.mark.parametrize("bad", ["gone.rb", "../elsewhere.txt", "/etc/passwd", ".env", "src"])
def test_a_path_must_be_a_readable_project_file(tmp_path, bad):
    root = project(tmp_path)
    assert bad in refused(tmp_path, root, report(read=[*READ, bad]))


def test_an_absolute_path_inside_the_project_is_refused_too(tmp_path):
    root = project(tmp_path)
    full = (root / "notes.txt").as_posix()
    found = refused(tmp_path, root, report(read=[*READ, full]), names=[*READ, "notes.txt"])
    assert "relative to the project folder" in found


def test_cited_files_must_be_read_and_hold_the_name(tmp_path):
    root = project(tmp_path)
    unread = entry(actions=[action("reuse", existing=[cited("notes.txt", "n")])])
    assert "notes.txt is cited but is not in read" in refused(tmp_path, root, report(unread))
    wrong = entry(actions=[action("reuse", existing=[cited(name="cancel_order")])])
    assert "does not contain cancel_order" in refused(tmp_path, root, report(wrong))


def test_evidence_is_checked_like_existing_work(tmp_path):
    root = project(tmp_path)
    claim = entry(criteria=[criterion(status="done", evidence=[cited(name="refund")])])
    assert "does not contain refund" in refused(tmp_path, root, report(claim))


def test_the_guide_must_be_read_when_there_is_one(tmp_path):
    root = project(tmp_path)
    found = refused(tmp_path, root, report(read=["src/orders.rb"]))
    assert "CLAUDE.md is not in context_report.read" in found


def test_a_project_without_a_guide_still_passes(tmp_path):
    root = project(tmp_path, guide=False)
    found = check(tmp_path, root, report(read=["src/orders.rb"]), names=["src/orders.rb"])
    assert found["guide_found"] is False


@pytest.mark.parametrize("where", ["files", "read_first"])
def test_an_existing_file_of_a_task_must_be_read(tmp_path, where):
    root = project(tmp_path)
    tasks = [task(**{"files": [], where: ["notes.txt"]})]
    found = refused(tmp_path, root, report(), tasks=tasks)
    assert "notes.txt is used by the plan but is not in context_report.read" in found


def test_binary_secret_folder_and_new_files_are_never_demanded(tmp_path):
    root = project(tmp_path)
    tasks = [task(files=["logo.bin", ".env", "src", "src/export.rb"])]
    check(tmp_path, root, report(), tasks=tasks)


def test_shape_coverage_and_evidence_problems(tmp_path):
    root = project(tmp_path)
    assert "context_report is missing" in refused(tmp_path, root, None)
    both = report(entry(actions=[]), read=[*READ, "gone.rb"])
    found = refused(tmp_path, root, both)
    assert "needs at least one action" in found and "gone.rb" in found
