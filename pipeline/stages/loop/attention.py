"""Why a task needs a person, in words a person can act on.

Every place the story loop stops a task names the cause here, so the page can show the issue,
a suggested fix and the right way to resume, instead of one line of exception text.

SETUP       the ground could not be prepared (a leftover branch with work, a missing setting)
CRASH       the task's code raised an error nobody planned for
MERGE       the merge of a built attempt was refused
CODE        the attempt was built and checked but not accepted: it needs a person's review
UNFINISHED  the attempt was left in the middle: it has not ended in done or failed
DEPENDENCY  a task it depends on did not finish
EXHAUSTED   the task failed every attempt it was allowed: Failed, a person may add one more

The suggested fix is a deterministic text, not an agent's answer, and it costs nothing.
"""

import re
from dataclasses import dataclass

from pipeline.stages.errors import BuildError
from pipeline.stages.preparing.prepare import PrepareError
from pipeline.workspace.vcs.git import GitError

_ATTEMPT = re.compile(r"attempt (\d+) is (\w+)")
_ERROR_NAME = re.compile(r"[A-Za-z_][A-Za-z0-9_.]*")

SETUP, CRASH, MERGE, CODE, UNFINISHED, DEPENDENCY, EXHAUSTED = (
    "setup", "crash", "merge", "code", "unfinished", "dependency", "exhausted",
  )  # fmt: skip


@dataclass(frozen=True)
class Attention:
    kind: str
    issue: str
    suggested_fix: str

    def as_dict(self) -> dict[str, str]:
        return {"kind": self.kind, "issue": self.issue, "suggested_fix": self.suggested_fix}


def _setup(key: str, message: str) -> Attention:
    if "already exists" in message:
        fix = (
            "The branch holds work of an earlier attempt. Continue from that work, or "
            "discard it and start the attempt again."
        )
    else:
        fix = (
            "Fix what the message names (a project setting or sign-in, the project folder or its "
            f"Git state), then resume {key}."
        )
    return Attention(SETUP, f"{key} could not be set up: {message}", fix)


def _crash(key: str, text: str) -> Attention:
    return Attention(
        CRASH,
        f"{key} stopped with an error: {text}",
        f"Read the error and the attempt's log. If the cause is gone, resume {key}; otherwise "
        "fix it first.",
    )


def _merge(key: str, message: str) -> Attention:
    return Attention(
        MERGE,
        f"The merge of {key} into the story branch was refused: {message}",
        "Look at what blocked the merge (conflicting files or a failed re-check) in the "
        f"attempt's worktree, fix it, then resume {key} to check and merge it again.",
    )


def from_error(key: str, exc: Exception) -> Attention:
    """An error that ended the task's run: a refusal to prepare, or a crash."""
    if isinstance(exc, PrepareError | BuildError | GitError):
        return _setup(key, str(exc))
    return _crash(key, f"{type(exc).__name__}: {exc}")


def from_merge(key: str, exc: Exception) -> Attention:
    return _merge(key, str(exc))


def from_attempt(key: str, number: int, outcome: str | None) -> Attention:
    """An attempt that ended in a way the loop does not retry on its own."""
    if outcome == "needs_review":
        return Attention(
            CODE,
            f"Attempt {number} of {key} was built and checked but not accepted: it needs a "
            "person's review.",
            "Read the reviewer's and tester's findings, then resume with an instruction "
            "telling the Builder what to change.",
        )
    return Attention(
        UNFINISHED,
        f"Attempt {number} of {key} was left unfinished ({outcome or 'no outcome'}).",
        f"Resume {key}: it goes on in the same attempt from the stage it had reached.",
    )


def from_exhausted(key: str, number: int, reasons: str) -> Attention:
    """The task failed its last allowed attempt: it is Failed, and a person may add one more."""
    why = f" Why the last one failed: {reasons}" if reasons else ""
    return Attention(
        EXHAUSTED,
        f"{key} failed all {number} of its attempts and has none left.{why}",
        "Read the reviewer's and tester's findings. If you can fix the cause, or tell the "
        "Builder what to change, press Retry once more: it adds one attempt, built fresh from "
        "the story branch.",
    )


def from_dependency(key: str, needed: str) -> Attention:
    return Attention(
        DEPENDENCY,
        f"{needed} did not finish, and {key} depends on it.",
        f"Fix and finish {needed} first. {key} starts once {needed} is merged.",
    )


def from_detail(key: str, detail: str) -> Attention | None:
    """The cause, read back from the one line the loop wrote before causes were recorded
    ("PrepareError: ...", "merge refused: ...", "attempt 2 is needs_review"). None: not known."""
    text = (detail or "").strip()
    name, _, rest = text.partition(": ")
    if rest and name in ("PrepareError", "BuildError", "GitError"):
        return _setup(key, rest)
    if rest and name == "merge refused":
        return _merge(key, rest)
    attempt = _ATTEMPT.fullmatch(text)
    if attempt:
        outcome = attempt.group(2)
        return from_attempt(
            key, int(attempt.group(1)), None if outcome == "unfinished" else outcome
        )
    if rest and _ERROR_NAME.fullmatch(name):
        return _crash(key, text)
    return None
