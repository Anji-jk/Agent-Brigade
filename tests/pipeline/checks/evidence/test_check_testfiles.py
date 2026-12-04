import pytest

from pipeline.checks.evidence import testfiles as t


@pytest.mark.parametrize(
    ("path", "expected"),
    [
        ("tests/test_a.py", True),
        ("backend/tests/helpers.py", True),
        ("frontend/src/__tests__/App.js", True),
        ("src/components/Button.test.jsx", True),
        ("src/components/Button.spec.ts", True),
        ("pkg/user_test.go", True),
        ("src/main/java/UserServiceTest.java", True),
        ("test_utils.py", True),
        ("src/latest.java", False),
        ("src/contest.py", False),
        ("frontend/src/index.css", False),
        ("backend/main.py", False),
        ("docs/testing-guide.md", False),
    ],
)
def test_a_test_file_is_known_by_its_place_or_its_name(path, expected):
    assert t.is_test_path(path) is expected


def test_the_test_places_a_task_lists_are_found():
    listed = ["src/app.py", "tests/", "src/a.test.js", "qa/check_app.py"]
    assert t.listed_test_paths(listed) == ["tests", "src/a.test.js"]


def test_what_the_tester_changed_outside_tests_is_listed():
    changed = ["tests/test_a.py", "src/app.py", "src/app.test.js", "qa/check_app.py"]
    assert t.writes_outside_tests(changed) == ["qa/check_app.py", "src/app.py"]


@pytest.mark.parametrize(
    "text",
    [
        "def test_a():\n    assert 1",
        "  async def test_b():\n    pass",
        "class TestThing:\n    pass",
        "describe('x', () => {})",
        "  it.each([1])('works', () => {})",
        "test('works', () => {})",
        "@Test\nvoid works() {}",
        "func TestWorks(t *testing.T) {}",
        "#[test]\nfn works() {}",
        "[Fact]\npublic void Works() {}",
        "Describe 'the script' {}",
    ],
)
def test_a_file_that_declares_a_test_holds_one(text):
    assert t.holds_a_test(text) is True


@pytest.mark.parametrize(
    "text",
    [
        "",
        "Write-Host 'run the app'\n",
        "def helper():\n    assert 1\n",
        "import pytest\n\n@pytest.fixture\ndef thing(): ...\n",
        "const contest = 1; // test the waters\n",
        "export function expect(x) { return x }\n",
    ],
)
def test_a_file_without_a_test_declaration_holds_none(text):
    assert t.holds_a_test(text) is False


@pytest.mark.parametrize(
    ("name", "file"),
    [
        ("tests/test_a.py::test_one", "tests/test_a.py"),
        ("tests/a.test.js", "tests/a.test.js"),
        (" tests\\a.test.js ", "tests/a.test.js"),
    ],
)
def test_the_file_is_taken_out_of_a_test_name(name, file):
    assert t.test_file_of(name) == file


def test_a_name_must_be_a_test_file_that_the_tester_wrote():
    wrote = ["tests/test_a.py", "src/app.py"]
    problems = t.named_test_problems(
        [
            "tests/test_a.py::test_one",
            "tests/test_missing.py",
            "src/app.py",
            "../tests/x.py",
            "-k",
        ],
        wrote,
    )
    assert problems == [
        "tests/test_missing.py: the Tester did not write this file",
        "src/app.py: not in a test location",
        "../tests/x.py: not a path inside the project",
        "-k: not a path inside the project",
    ]


ONE = "def test_a():\n    assert 1\n"


@pytest.mark.parametrize(
    "command",
    [
        ".venv\\Scripts\\python.exe -m pytest -q", "pytest tests/test_a.py", "npm test",
        "cd frontend && npm run test:unit", "yarn test", "npx vitest run", "npx jest",
        "python -m unittest", "go test ./...", "cargo test", "./gradlew test",
        "mvn -q verify", "dotnet test", "make lint test",
        "cd frontend && node --test test/unit/a.test.js",
        "node.exe --experimental-vm-modules --test 'test/**/*.test.js'",
    ],
)  # fmt: skip
def test_a_command_that_runs_tests_is_known(command):
    assert t.runs_tests(command)


@pytest.mark.parametrize(
    "command",
    [
        "cd frontend && npm run build", "cd frontend && npx eslint .", "ruff check .",
        "ruff check tests", "go vet ./test", "npm ci", "tsc --noEmit",
        "cargo build && ls test",
        "node server.mjs", "node scripts/build.mjs --test", "node --test-only a.js",
        "npx playwright install chromium",
    ],
)  # fmt: skip
def test_a_build_or_lint_command_does_not_run_tests(command):
    assert not t.runs_tests(command)


def test_documentation_in_a_test_folder_is_not_a_guarded_test():
    assert t.is_guarded_test("tests/test_a.py") and t.is_guarded_test("tests/data/golden.txt")
    assert not t.is_guarded_test("docs/specs/design.md")
    assert not t.is_guarded_test("src/app.py")


def problems(after, declared=False, before=ONE):
    return t.change_problems("tests/a.py", before, after, declared=declared)


NEW = "def test_b():\n    assert 2\n"
