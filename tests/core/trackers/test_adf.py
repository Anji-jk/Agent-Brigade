"""Atlassian rich text: text to ADF and back."""

from core.trackers.jira.adf import adf_to_text, text_to_adf


def test_adf_round_trip_keeps_paragraphs_and_lines():
    text = "Acceptance criteria:\n- one\n- two\n\nSecond paragraph"
    assert adf_to_text(text_to_adf(text)).strip() == text


def test_adf_lists_code_and_mentions():
    doc = {
        "type": "doc",
        "content": [
            {
                "type": "bulletList",
                "content": [
                    {
                        "type": "listItem",
                        "content": [
                            {"type": "paragraph", "content": [{"type": "text", "text": "a"}]}
                        ],
                    },
                ],
            },
            {"type": "codeBlock", "content": [{"type": "text", "text": "x = 1"}]},
            {
                "type": "paragraph",
                "content": [
                    {"type": "mention", "attrs": {"text": "@Anji"}},
                    {"type": "unknownThing"},
                ],
            },
        ],
    }
    assert adf_to_text(doc) == "- a\n\n```\nx = 1\n```\n\n@Anji\n\n"
    assert adf_to_text(None) == "" and adf_to_text(42) == ""
