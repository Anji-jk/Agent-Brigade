"use strict";
/*
 * What happens to each requirement point, written to be read: a one-line answer, then the
 * points grouped under the Story they belong to, so a key, title and status appear once.
 * Reasons and Sub-tasks are folded away for covered points and shown for the points that
 * change something. Everything from the plan is put in as text, never as markup.
 */
window.Brigade = window.Brigade || {};

Brigade.planCoverage = (function () {
  // In the order a reviewer needs them: what wants a decision or changes the tracker comes first.
  const GROUPS = [
    ["question", "Needs your answer", "need your answer"],
    ["update", "Changes to existing Stories", "change an existing Story"],
    ["new", "Needs a new Story", "need a new Story"],
    ["covered", "Already written in the tracker", "already written in the tracker"],
  ];

  function el(tag, className, text) {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text !== undefined) node.textContent = text;
    return node;
  }

  function item(plan, key) {
    return (plan.before || {})[key] || null;
  }

  /** The Story a row belongs under: a named Story, else the Story of a named Sub-task. */
  function storyOf(plan, row) {
    const keys = [row.closest, ...(row.items || [])].filter(Boolean);
    if (row.outcome === "new") return "";
    const story = keys.find((key) => (item(plan, key) || {}).kind === "story");
    if (story) return story;
    const child = keys.find((key) => (item(plan, key) || {}).parent);
    return child ? item(plan, child).parent : keys[0] || "";
  }

  function chip(status) {
    return el("span", "plan-status" + (/review|done/i.test(status) ? " finished" : ""), status);
  }

  function storyHead(plan, key, jiraSite, keyLabel) {
    const head = el("div", "plan-group-head");
    const found = item(plan, key);
    head.append(keyLabel(key, jiraSite), el("span", "plan-group-title", found ? found.summary : ""));
    if (found) head.append(chip(found.status));
    return head;
  }

  function related(plan, row, storyKey) {
    const keys = [...new Set([...(row.items || []), row.closest].filter(Boolean))];
    return keys
      .filter((key) => key !== storyKey)
      .map((key) => {
        const found = item(plan, key);
        return found ? key + " " + found.summary + " (" + found.status + ")" : key;
      });
  }

  function pointLine(plan, row, text, storyKey) {
    const covered = row.outcome === "covered";
    const line = el(covered ? "details" : "div", "plan-point");
    const title = el(covered ? "summary" : "div", "plan-point-text");
    title.append(el("span", "plan-point-id", row.point), el("span", "", text));
    line.append(title, el("div", "plan-why", row.reason));
    const others = related(plan, row, storyKey);
    if (others.length) {
      const list = el("ul", "plan-related");
      others.forEach((other) => list.append(el("li", "", other)));
      line.append(el("div", "plan-why", covered ? "Also in:" : "Closest existing work:"), list);
    }
    return line;
  }

  function group(plan, rows, texts, jiraSite, keyLabel) {
    const byStory = new Map();
    for (const row of rows) {
      const key = storyOf(plan, row);
      if (!byStory.has(key)) byStory.set(key, []);
      byStory.get(key).push(row);
    }
    return [...byStory].map(([key, own]) => {
      const card = el("div", "plan-group");
      if (key) card.append(storyHead(plan, key, jiraSite, keyLabel));
      own.forEach((row) => card.append(pointLine(plan, row, texts.get(row.point) || "", key)));
      return card;
    });
  }

  /** "need your answer" for one point: "needs your answer". */
  const one = (words) => words.replace(/^(need|change)\b/, "$1s");

  function headline(rows) {
    const total = rows.length + (rows.length === 1 ? " point" : " points");
    const parts = GROUPS.map(([outcome, , words]) => [rows.filter((r) => r.outcome === outcome).length, words])
      .filter(([count]) => count)
      .map(([count, words]) => (count === rows.length && count > 1 ? "all " : count + " ") + (count === 1 ? one(words) : words));
    return total + ": " + parts.join(", ");
  }

  function render(plan, jiraSite, keyLabel) {
    const rows = (plan && plan.coverage) || [];
    if (!rows.length) return null;
    const texts = new Map((plan.points || []).map((p) => [p.id, p.text]));
    const box = el("div", "plan-coverage");
    box.append(el("div", "plan-headline", headline(rows)));
    const changes = rows.some((row) => row.outcome !== "covered");
    for (const [outcome, title] of GROUPS) {
      const own = rows.filter((row) => row.outcome === outcome);
      if (!own.length) continue;
      // When something else needs attention, what is already covered starts folded away.
      const folded = outcome === "covered" && changes;
      const section = el(folded ? "details" : "div", "plan-outcome-group");
      section.append(el(folded ? "summary" : "div", "plan-section-title", title + " (" + own.length + ")"));
      if (outcome === "covered") {
        section.append(el("div", "muted small", "Written in the tracker does not mean built. Select a point to see why."));
      }
      section.append(...group(plan, own, texts, jiraSite, keyLabel));
      box.append(section);
    }
    return box;
  }

  return { render };
})();
