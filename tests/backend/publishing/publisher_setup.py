"""Helpers of the publisher API tests: a proposal, starting a chat and a .docx file."""

import io
import json

from docx import Document

CRITERIA = "Acceptance criteria:\n- done"


def proposal(summary="Certificate expiry reminder", epic="SMT-2"):
    block = {
        "points": [{"id": "R1", "text": "a reminder"}],
        "coverage": [{"point": "R1", "outcome": "new", "reason": "nothing has it"}],
        "stories": [
            {
                "points": ["R1"],
                "why_not": "Nothing is close.",
                "epic": epic,
                "summary": summary,
                "description": CRITERIA,
                "subtasks": [
                    {"summary": "Backend job", "description": CRITERIA, "labels": ["backend"]},
                    {
                        "summary": "Documentation: Docs",
                        "description": CRITERIA,
                        "labels": ["documentation"],
                    },
                ],
            }
        ],
    }
    tree = f"Story: {summary}\n  Sub-task: Backend job\n  Sub-task: Documentation: Docs"
    return f"{tree}\n\n```plan\n{json.dumps(block)}\n```"


def start(client, text="Remind people before certificates expire"):
    response = client.post("/api/publisher/sessions", data={"text": text})
    assert response.status_code == 200, response.text
    return response.json()


def docx_bytes(*paragraphs):
    document = Document()
    for text in paragraphs:
        document.add_paragraph(text)
    out = io.BytesIO()
    document.save(out)
    return out.getvalue()
