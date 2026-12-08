"use strict";
/*
 * The Needs Attention window of one task: what went wrong, a suggested fix, and an instruction
 * for its agent (required for Needs review: Resume stays off until one is typed). open() resolves to { message, retry } when its button was pressed
 * (Resume, or Retry once more for a task with no attempts left), or to undefined when the window
 * was closed. Everything shown is set as text, never as HTML: it was
 * written by agents and by errors.
 */
window.Brigade = window.Brigade || {};

Brigade.orchAttention = (function () {
  const { el } = Brigade.dom;
  const MAX = 2000; // the server's limit for an instruction
  // what each cause is called, and whether its agent can be given an instruction for it
  const KINDS = {
    setup: { label: "Setup failed", instruct: false },
    crash: { label: "Stopped with an error", instruct: true },
    merge: { label: "Merge refused", instruct: false },
    code: { label: "Needs review", instruct: true, required: true },
    unfinished: { label: "Left unfinished", instruct: true },
    dependency: { label: "Waiting for another task", instruct: false },
    // all its attempts failed: the one button adds an attempt instead of resuming one
    exhausted: { label: "Failed, no attempts left", instruct: true, retry: true },
    unknown: { label: "Needs a person", instruct: true },
  };

  const kindOf = (attention) => KINDS[attention.kind] || KINDS.unknown;

  function section(title, text, className) {
    const box = el("section", "attn-part " + (className || ""));
    box.append(el("h3", "attn-title", title), el("p", "attn-text", text));
    return box;
  }

  /** The window's body: the issue, the suggested fix and (when it helps) the instruction box. */
  function body(attention) {
    const kind = kindOf(attention);
    const box = el("div", "popup-body attn-body");
    box.append(
      el("span", "orch-chip orch-bad attn-kind", kind.label),
      section("Issue", attention.issue),
      section("Suggested fix", attention.suggested_fix, "attn-fix"),
    );
    let field = null;
    if (kind.instruct) {
      const label = el("label", "attn-part");
      label.append(el("span", "attn-title", `Your instructions (${kind.required ? "required" : "optional"})`));
      field = el("textarea", "attn-input");
      field.rows = 4;
      field.maxLength = MAX;
      field.placeholder = "Say what to change, for example: reject empty emails.";
      label.append(field);
      box.append(label);
    }
    return { box, field };
  }

  async function open(task) {
    const { box, field } = body(task.attention);
    const kind = kindOf(task.attention);
    const retry = Boolean(kind.retry);
    const popup = Brigade.popup.open({
      title: task.key + (retry ? " failed" : " needs attention"),
      iconName: "warn",
      body: box,
      buttons: [
        { label: retry ? "Retry once more" : "Resume", value: "go", kind: "primary" },
        { label: "Close", value: "close" },
      ],
    });
    if (kind.required) {
      const go = popup.button("go");
      go.disabled = true;
      field.addEventListener("input", () => (go.disabled = !field.value.trim()));
    }
    const answer = await popup.closed;
    return answer === "go" ? { message: field ? field.value.trim() : "", retry } : undefined;
  }

  return { open, kindOf };
})();