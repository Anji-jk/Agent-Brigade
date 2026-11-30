"""A fake Claude Code for tests: answers from a script and writes a transcript like the real one.

The transcript lines follow the real format read in pipeline.publisher.agent.transcript (see
tests/pipeline/publisher/fixtures/transcript_sample.jsonl), so a test can send messages and then
open the chat again, the way the Publisher tab does. An answer may also be an exception (the
agent fails) or a function of the request (an agent that does something besides answering).
A request with an events file also gets the Read calls for the files its answer says it read.
"""

import json
from collections.abc import Callable
from pathlib import Path

from pipeline.publisher.agent.transcript import project_folder_name
from pipeline.runner.agent_types import AgentError, AgentReply, AgentRequest

Answer = str | Exception | Callable[[AgentRequest], str]


class FakeClaude:
    def __init__(self, claude_home: Path, *answers: Answer) -> None:
        self.claude_home = claude_home
        self.answers = list(answers)
        self.requests: list[AgentRequest] = []
        self.unread: set[str] = set()  # files an answer lists but "never opened"
        self._messages = 0
        self._calls = 0

    def say(self, *answers: Answer) -> "FakeClaude":
        self.answers.extend(answers)
        return self

    def transcript(self, request: AgentRequest) -> Path:
        folder = self.claude_home / "projects" / project_folder_name(request.cwd)
        return folder / f"{request.session_id}.jsonl"

    def run(self, request: AgentRequest) -> AgentReply:
        self.requests.append(request)
        return self.answer(request, self.answers.pop(0))

    def events(self, request: AgentRequest, answer: str) -> None:
        """The event stream of a real run: one Read call for each file the answer says it read."""
        try:
            said = json.loads(answer)
            read = said.get("context_report", said).get("read", [])
        except (ValueError, AttributeError):
            read = []
        request.events_file.parent.mkdir(parents=True, exist_ok=True)
        with request.events_file.open("a", encoding="utf-8") as out:
            for path in read:
                if path in self.unread:
                    continue
                self._calls += 1
                use = {"type": "tool_use", "id": f"call_{self._calls}", "name": "Read"}
                use["input"] = {"file_path": str(request.add_dirs[0] / path)}
                result = {"type": "tool_result", "tool_use_id": use["id"], "is_error": False}
                for kind, block in (("assistant", use), ("user", result)):
                    line = {"type": kind, "message": {"content": [block]}}
                    print(json.dumps(line), file=out)

    def answer(self, request: AgentRequest, answer: Answer) -> AgentReply:
        path = self.transcript(request)
        if request.resume and not path.is_file():
            raise AgentError(f"No conversation found with session ID: {request.session_id}")
        if isinstance(answer, Exception):
            raise answer
        if callable(answer):  # an answer that also does something, as a misbehaving agent might
            answer = answer(request)
        if request.events_file is not None:
            self.events(request, answer)
        self._messages += 1
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8") as out:
            for record in (
                {"type": "user", "message": {"role": "user", "content": request.prompt}},
                {
                    "type": "assistant",
                    "message": {
                        "role": "assistant",
                        "id": f"msg_{self._messages}",
                        "content": [{"type": "text", "text": answer}],
                    },
                },
            ):
                record.update(sessionId=request.session_id, timestamp="2026-11-11T12:00:00Z")
                print(json.dumps(record), file=out)
        return AgentReply(
            text=answer,
            session_id=request.session_id,
            cost_usd=0.01,
            turns=3,
            duration_ms=1500,
            input_tokens=120,
            output_tokens=30,
            cache_tokens=4000,
        )
