"""The GitHub setup check: what it reports, where it sends the person, and that it only reads."""

from core.trackers.contract import Tracker
from core.trackers.github.adapter import GitHubTracker
from core.trackers.github.clients.issues import IssuesClient
from core.trackers.github.clients.projects import ProjectClient
from core.trackers.github.kinds import TYPES_URL
from core.trackers.names import StatusNames
from tests.doubles.github import BOARD, OWNER, REPO, FakeGitHub

NAMES = StatusNames("To Do", "In Progress", "In Review", "Done", "Error")
ISSUE_TOKEN, PROJECT_TOKEN = "ghp_issueSECRET111", "ghp_projectSECRET222"


def good() -> FakeGitHub:
    return (
        FakeGitHub()
        .add(1, "epic", "Accounts")
        .add(2, "story", "Sign in", parent=1)
        .add(3, "sub-task", "Form", parent=2)
    )


def tracker(fake: FakeGitHub) -> GitHubTracker:
    """The adapter with two distinct tokens, so a test can look for each in the report."""
    issues = IssuesClient(REPO, token=ISSUE_TOKEN, opener=fake)
    project = ProjectClient(OWNER, BOARD, token=PROJECT_TOKEN, opener=fake, sleep=lambda _s: None)
    return GitHubTracker(issues, project, "SMT", NAMES, sleep=lambda _s: None)


def check(report, words: str):
    """The one check whose `what` holds `words`."""
    (found,) = [c for c in report.checks if words.lower() in c.what.lower()]
    return found


def only_read(fake: FakeGitHub) -> bool:
    return bool(fake.requests) and all(method == "GET" for method, _ in fake.requests)


def test_all_good_board_is_ready():
    fake = good()
    report = tracker(fake).check_setup()
    assert isinstance(tracker(fake), Tracker)
    assert report.tracker == "github"
    assert report.ready
    assert all(c.ok is True for c in report.checks), [c.what for c in report.checks if not c.ok]
    assert only_read(fake)


def test_a_missing_epic_type_stops_planning_and_says_where_to_create_it():
    fake = good()
    fake.types.discard("Epic")
    report = tracker(fake).check_setup()
    epic = check(report, "issue type Epic")
    assert epic.ok is False
    assert "create" in epic.fix.lower()
    assert epic.url == TYPES_URL == "https://github.com/settings/issue-types"
    assert check(report, "issue type Story").ok is True
    assert not report.ready
    assert ("GET", "https://api.github.com/user/issue-types") in fake.requests
    assert only_read(fake)


def test_a_turned_off_type_counts_as_missing():
    fake = good()
    fake.disabled_types = {"Sub-task"}
    sub_task = check(tracker(fake).check_setup(), "issue type Sub-task")
    assert sub_task.ok is False and "turned-on" in sub_task.what


def test_types_are_listed_even_when_the_repository_has_no_issues():
    report = tracker(FakeGitHub()).check_setup()
    assert all(check(report, f"issue type {name}").ok is True for name in ("Epic", "Story"))
    assert report.ready


def test_unlisted_types_ask_for_read_user_and_fall_back_to_the_newest_issues():
    fake = FakeGitHub().add(2, "story", "Sign in").add(3, "sub-task", "Form", parent=2)
    fake.types_listed = False  # GitHub refuses: the token lacks `read:user`
    report = tracker(fake).check_setup()
    unlisted = check(report, "could not be listed")
    assert unlisted.ok is None and "404" in unlisted.what
    assert "`read:user`" in unlisted.fix and "BRIGADE_GITHUB_PROJECT_TOKEN" in unlisted.fix
    epic = check(report, "issue type Epic")
    assert epic.ok is None and "confirm" in epic.what.lower()
    assert check(report, "issue type Story").ok is True
    assert report.ready
    assert only_read(fake)


def test_untyped_issues_are_counted_and_only_warn():
    fake = good().add(4, None, "Old").add(5, "story", type_name="Task")
    report = tracker(fake).check_setup()
    untyped = check(report, "no issue type")
    assert untyped.ok is None
    assert "2 of the newest 5" in untyped.what
    assert report.ready


def test_fine_grained_project_token_is_reported_wrong():
    fake = good()
    fake.scopes = None  # a fine-grained token: GitHub sends no X-OAuth-Scopes header
    report = tracker(fake).check_setup()
    scope = check(report, "fine-grained")
    assert scope.ok is False
    assert "classic token with the `project` scope" in scope.what
    assert "BRIGADE_GITHUB_PROJECT_TOKEN" in scope.fix
    assert scope.url.startswith("https://github.com/settings/tokens")
    assert not report.ready


def test_a_classic_token_without_the_project_scope_is_wrong():
    fake = good()
    fake.scopes = "read:project, repo"
    scope = check(tracker(fake).check_setup(), "scope")
    assert scope.ok is False
    assert "read:project, repo" in scope.what


def test_missing_status_options_are_listed_by_name():
    fake = good()
    fake.statuses = ["To Do", "In Progress", "Done"]
    report = tracker(fake).check_setup()
    status = check(report, "Status field")
    assert status.ok is False
    assert "In Review, Error" in status.what
    assert "In Review, Error" in status.fix
    assert status.url == f"https://github.com/users/{OWNER}/projects/{BOARD}"
    assert not report.ready
    assert only_read(fake)


def test_a_board_without_a_status_field_is_not_ready():
    fake = good()
    fake.status_field = False
    status = check(tracker(fake).check_setup(), "Status field")
    assert status.ok is False and "single-select" in status.fix


def test_an_unreadable_repository_still_checks_the_board():
    fake = good()
    fake.fail_once("GET", f"/repos/{REPO}", 404)
    report = tracker(fake).check_setup()
    repository = check(report, f"Repository {REPO}")
    assert repository.ok is False and "404" in repository.what
    assert check(report, "Status field").ok is True
    assert check(report, "scope").ok is True
    assert not report.ready


def test_a_read_only_account_cannot_write_issues():
    fake = good()
    fake.permissions = {"admin": False, "maintain": False, "push": False, "triage": False}
    writes = check(tracker(fake).check_setup(), "write")
    assert writes.ok is False


def test_unknown_permissions_are_reported_as_unknown():
    fake = good()
    fake.permissions = None
    writes = check(tracker(fake).check_setup(), "write")
    assert writes.ok is None and "could not be read" in writes.what


def test_an_unreadable_board_fails_the_board_checks_with_the_reason():
    fake = good()
    fake.fail_once("GET", f"/projectsV2/{BOARD}", 401)
    report = tracker(fake).check_setup()
    board = check(report, f"Project {BOARD} of {OWNER}")
    assert board.ok is False and "401" in board.what
    status = check(report, "Status field")
    assert status.ok is False and "cannot be read" in status.what
    assert check(report, f"Repository {REPO}").ok is True


def test_a_token_never_appears_in_any_check_text():
    texts = []
    for status in (None, 401, 403, 404, 500):
        fake = good()
        fake.scopes = None if status == 403 else "repo"
        if status is not None:
            for ending in (
                f"/repos/{REPO}",
                "/issues",
                "/issue-types",
                f"/projectsV2/{BOARD}",
                "/fields",
            ):
                fake.fail_once("GET", ending, status)
        report = tracker(fake).check_setup()
        texts += [f"{c.what} {c.fix} {c.url}" for c in report.checks]
        assert only_read(fake)
    for token in (ISSUE_TOKEN, PROJECT_TOKEN):
        for part in (token, token[4:], token[-8:]):
            assert not any(part in text for text in texts)


def test_triage_access_does_not_count_as_writing_issues():
    fake = good()
    fake.permissions = {"admin": False, "maintain": False, "push": False, "triage": True}
    writes = check(tracker(fake).check_setup(), "write")
    assert writes.ok is False
    assert "triage" in writes.what and "edit" in writes.what


def test_an_unreadable_board_says_why_by_status_and_how_to_fix_it():
    fake = good()
    fake.fail_once("GET", f"/projectsV2/{BOARD}", 404)
    board = check(tracker(fake).check_setup(), f"Project {BOARD} of {OWNER}")
    assert board.what.endswith("(HTTP 404).")
    assert "classic token" in board.fix


def test_an_unreadable_status_field_says_what_to_check():
    fake = good()
    fake.fail_once("GET", "/fields", 403)
    status = check(tracker(fake).check_setup(), "Status field")
    assert status.ok is False and "403" in status.what
    assert status.fix and status.url == f"https://github.com/users/{OWNER}/projects/{BOARD}"
