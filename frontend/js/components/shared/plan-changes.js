"use strict";
/*
 * The parts of a plan that need a decision or change existing work: the open questions, and
 * every change to an existing Story with its old and new text. The requirement's points are
 * drawn by plan-coverage.js. Everything from the plan is put in as text, never as markup.
 */
window.Brigade = window.Brigade || {};

Brigade.planChanges = (function () {
  function el(tag, className, text) {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text !== undefined) node.textContent = text;
    return node;
  }

  function section(title, className) {
    const box = el("div", "plan-section " + (className || ""));
    box.append(el("b", "plan-section-title", title));
    return box;
  }

  function named(plan, key) {
    const item = (plan.before || {})[key];
    return item ? key + " (" + item.status + ")" : key;
  }

  function questions(plan) {
    if (!(plan.questions || []).length) return null;
    const box = section("Open questions: Confirm is blocked until they are answered", "plan-questions");
    for (const q of plan.questions) {
      const about = (q.items || []).map((key) => named(plan, key)).join(", ");
      box.append(el("div", "plan-question", q.text + (about ? " [" + about + "]" : "")));
    }
    return box;
  }

  /** A large project: which Epics were read, so a missing one can be pointed out. */
  function scope(plan) {
    if (!plan.scope) return null;
    const box = section("Epics read in full (" + plan.scope.length + ")", "plan-scope");
    for (const epic of plan.scope) {
      const line = el("div", "plan-question");
      line.append(el("b", "", epic.key + " "), el("span", "", epic.summary));
      if (epic.reason) line.append(el("div", "muted small", epic.reason));
      box.append(line);
    }
    box.append(el("div", "plan-warning", "Other Epics were not read. If one is missing, tell the Publisher before you press Confirm."));
    return box;
  }

  function oldAndNew(oldText, newText) {
    const pair = el("div", "plan-edit");
    pair.append(el("pre", "plan-old", oldText), el("pre", "plan-new", newText || "(removed)"));
    return pair;
  }

  function editsOf(change, before) {
    const nodes = [];
    if (change.new_summary) nodes.push(el("div", "muted small", "Title"), oldAndNew((before || {}).summary || "", change.new_summary));
    for (const edit of change.edits || []) nodes.push(oldAndNew(edit.find, edit.replace));
    return nodes;
  }

  function currentText(before) {
    if (!before || !before.description) return null;
    const box = el("details", "item-details");
    box.append(el("summary", "", "Current description"), el("pre", "", before.description));
    return box;
  }

  function warnings(before) {
    const found = [];
    if (!before) return found;
    if (/review|done/i.test(before.status)) found.push("This Story is " + before.status + ". Its status is not changed.");
    if (before.planned) found.push("Brigade has planned or started work here. Plan this Story again before building.");
    return found.map((text) => el("div", "plan-warning", "Warning: " + text));
  }

  function subtaskEdit(plan, edit) {
    const before = (plan.before || {})[edit.key];
    const box = el("div", "plan-subedit");
    box.append(el("b", "", "Edit Sub-task " + edit.key + (before ? ": " + before.summary : "")));
    if (before && before.state === "protected") {
      box.append(el("div", "plan-warning danger", "Warning: this Sub-task is planned or started. Confirm only if you chose to edit it."));
    }
    box.append(...editsOf(edit, before));
    return box;
  }

  /** helpers: {keyLabel, details, icon} from the plan tree; keys: this update's new keys. */
  function updateCard(plan, change, keys, jiraSite, helpers) {
    const before = (plan.before || {})[change.story];
    const card = el("div", "plan-story plan-update");
    const head = el("div", "plan-title");
    const name = el("b");
    name.append(helpers.keyLabel(change.story, jiraSite), " " + (before ? before.summary : ""));
    head.append(name, el("span", "muted", " existing Story" + (before ? " · " + before.status : "")));
    card.append(head, ...warnings(before), ...editsOf(change, before));
    for (const text of change.add_criteria || []) card.append(el("pre", "plan-new", "+ criterion: " + text));
    const current = currentText(before);
    if (current) card.append(current);
    for (const edit of change.subtask_edits || []) card.append(subtaskEdit(plan, edit));
    const list = el("ul", "plan-subtasks");
    (change.new_subtasks || []).forEach((subtask, n) => {
      const li = el("li");
      li.append(helpers.icon("check"), helpers.keyLabel(keys[n], jiraSite), " " + subtask.summary);
      li.append(helpers.details(subtask.description));
      list.append(li);
    });
    card.append(list);
    return card;
  }

  return { questions, scope, updateCard };
})();
