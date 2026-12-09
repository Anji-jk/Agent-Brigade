"use strict";
/*
* The "Plan" tree of a proposal: Epic > Story > Sub-task, with type badges.
* Before Confirm every Story and Sub-task carries a "New" badge; after Confirm the real tracker keys
* replace them, as links. Keys come in creation order: the new Sub-tasks of each update,
* then each new Story and its Sub-tasks. Changes to existing work are drawn by plan-changes.js.
*/
window.Brigade = window.Brigade || {};
 
Brigade.planTree = (function () {
  function el(tag, className, text) {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text !== undefined) node.textContent = text;
    return node;
  }
 
  function icon(name) {
    const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
    svg.setAttribute("class", "icon");
    const use = document.createElementNS("http://www.w3.org/2000/svg", "use");
    use.setAttribute("href", "#i-" + name);
    svg.append(use);
    return svg;
  }
 
  function badge(kind, label, iconName) {
    const node = el("span", "badge badge-" + kind);
    node.append(icon(iconName), label);
    return node;
  }
 
  /** The first plain sentence of a description, without its "Business context:" style label. */
  function gist(description) {
    const first = String(description || "")
      .split("\n")
      .map((line) => line.trim())
      .find((line) => line && !/^acceptance criteria:?$/i.test(line));
    if (!first) return "";
    const text = first.replace(/^[A-Za-z ]{3,30}:\s*/, "");
    return text.length > 180 ? text.slice(0, 177) + "..." : text;
  }
 
  /** browse: the tracker's address of an item's page (Brigade.projects.browseTemplate). */
  function keyLabel(key, browse) {
    if (!key) return el("span", "new", "New");
    const url = Brigade.projects.browseUrl(key, browse);
    if (!url) return el("span", "key", key);
    const link = el("a", "key", key);
    link.href = url;
    link.target = "_blank";
    link.rel = "noopener";
    return link;
  }
 
  function details(description) {
    const box = el("details", "item-details");
    box.append(el("summary", "", "Description and acceptance criteria"));
    box.append(el("pre", "", description || ""));
    return box;
  }
 
  /** plan: {stories: [...]}; keys: created keys in creation order, or null before Confirm. */
  function render(plan, keys, browse) {
    const root = el("div", "plan");
    const head = el("div", "plan-head");
    head.append(icon("diamond"), "Plan");
    root.append(head);
 
    const remaining = (keys || []).slice();
    const full = plan || {};
    const changes = Brigade.planChanges;
    const points = Brigade.planCoverage.render(full, browse, keyLabel);
    root.append(...[changes.scope(full), changes.questions(full), points].filter(Boolean));
    for (const update of full.updates || []) {
      const added = (update.new_subtasks || []).map(() => remaining.shift() || null);
      root.append(changes.updateCard(full, update, added, browse, { keyLabel, details, icon }));
    }
    const byEpic = new Map();
    for (const story of (plan && plan.stories) || []) {
      const epic = String(story.epic || "").toUpperCase();
      if (!byEpic.has(epic)) byEpic.set(epic, []);
      const storyKey = remaining.shift() || null;
      const subKeys = (story.subtasks || []).map(() => remaining.shift() || null);
      byEpic.get(epic).push({ story, storyKey, subKeys });
    }
 
    for (const [epic, items] of byEpic) {
      const epicRow = el("div", "plan-epic");
      epicRow.append(badge("epic", "Epic", "bolt"));
      const title = el("div", "plan-title");
      title.append(keyLabel(epic, browse), el("span", "muted", " existing epic"));
      epicRow.append(title);
      root.append(epicRow);
 
      const stories = el("div", "plan-stories");
      for (const { story, storyKey, subKeys } of items) {
        const box = el("div", "plan-story");
        const row = el("div", "plan-story-row");
        row.append(badge("story", storyKey ? "Story" : "New Story", "book"));
        const text = el("div", "plan-title");
        const name = el("b");
        name.append(keyLabel(storyKey, browse), " " + (story.summary || ""));
        text.append(name, el("div", "muted", gist(story.description)));
        row.append(text);
        box.append(row, details(story.description));
        if (story.why_not) {
          const closest = story.closest ? " Closest: " + story.closest + "." : "";
          box.append(el("div", "muted small", "Why not existing work: " + story.why_not + closest));
        }
 
        const list = el("ul", "plan-subtasks");
        (story.subtasks || []).forEach((subtask, n) => {
          const li = el("li");
          li.append(icon("check"), keyLabel(subKeys[n], browse), " " + (subtask.summary || ""));
          for (const label of subtask.labels || []) li.append(el("span", "label", label));
          li.append(details(subtask.description));
          list.append(li);
        });
        box.append(list);
        stories.append(box);
      }
      root.append(stories);
    }
    return root;
  }
 
  function counts(plan) {
    const stories = (plan && plan.stories) || [];
    const subtasks = stories.reduce((n, s) => n + (s.subtasks || []).length, 0);
    const word = (n, one, many) => n + " " + (n === 1 ? one : many);
    const text = word(stories.length, "new Story", "new Stories") + ", " + word(subtasks, "Sub-task", "Sub-tasks");
    const updates = (plan && plan.updates) || [];
    if (!updates.length) return text;
    const added = updates.reduce((n, u) => n + (u.new_subtasks || []).length, 0);
    const edited = updates.reduce((n, u) => n + (u.subtask_edits || []).length, 0);
    return word(updates.length, "updated Story", "updated Stories") + " (" + added + " added, " + edited + " edited), " + text;
  }
 
  /** The same plan, whatever extra fields or casing it was stored with. */
  function signature(plan) {
    const full = plan || {};
    return JSON.stringify([
      (full.stories || []).map((s) => [
        String(s.epic || "").toUpperCase(),
        s.summary,
        (s.subtasks || []).map((t) => t.summary),
      ]),
      (full.updates || []).map((u) => [
        String(u.story || "").toUpperCase(),
        (u.edits || []).map((e) => e.replace),
        u.add_criteria || [],
        (u.subtask_edits || []).map((e) => String(e.key).toUpperCase()),
        (u.new_subtasks || []).map((t) => t.summary),
      ]),
      (full.points || []).map((p) => p.text),
      (full.questions || []).map((q) => q.text),
    ]);
  }
 
  return { render, counts, signature, icon };
})();