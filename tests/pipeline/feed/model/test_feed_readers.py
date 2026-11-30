from core.files.atomic import write_json_atomic
from pipeline.feed import reports
from pipeline.feed.model.readers import json_lines, read_lines
from pipeline.stages.attempt.stage_inputs import report_path

RUN = "SMT-61-20261113-6b1a"


def test_the_reports_carry_the_test_changes(tmp_path):
    for stage, name in (("test", "updated_tests"), ("test", "blocked_tests"),
                        ("judge", "test_changes")):  # fmt: skip
        write_json_atomic(report_path(tmp_path, RUN, stage, "SMT-62", 1), {name: [{"a": "b"}]})
        assert reports.stage_report(tmp_path, RUN, "SMT-62", 1, stage)[name] == [{"a": "b"}]


def test_a_missing_file_has_no_lines(tmp_path):
    assert read_lines(tmp_path / "none.jsonl") == []
    assert json_lines(tmp_path / "none.jsonl") == []


def test_lines_keep_their_line_numbers_when_one_is_bad(tmp_path):
    path = tmp_path / "e.jsonl"
    path.write_text('{"a": 1}\nnot json\n[1, 2]\n{"b": 2}\n{"torn": ', encoding="utf-8")
    assert json_lines(path) == [(0, {"a": 1}), (3, {"b": 2})]


def test_undecodable_bytes_do_not_stop_reading(tmp_path):
    path = tmp_path / "e.jsonl"
    path.write_bytes(b'{"a": "\xff"}\n')
    assert len(json_lines(path)) == 1
