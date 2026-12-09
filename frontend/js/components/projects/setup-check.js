"use strict";
/*
 * The Projects form's Check setup button: asks /api/projects/{id}/setup-check (backend/api/projects.py)
 * what the saved project's tracker still lacks, and lists each check (✓ fine, ✗ missing, ! cannot be
 * told) with what to do and a link to where to do it. The check only reads the tracker.
 * Text from the server is only ever set as text, and only an http(s) address becomes a link.
 */
window.Brigade = window.Brigade || {};

Brigade.projectSetup = (function () {
  const { $, el, api } = Brigade.dom;
  const MARKS = {
    true: ["✓", "ok", "Fine"],
    false: ["✗", "bad", "Missing"],
    null: ["!", "warn", "Cannot be told"],
  };
  let asked = 0; // moves with every check and every project shown: a late answer is dropped

  /** A link that opens in a new tab, or null when `url` is not an http(s) address. */
  function link(url) {
    let parsed;
    try {
      parsed = new URL(url);
    } catch (error) {
      return null;
    }
    if (parsed.protocol !== "https:" && parsed.protocol !== "http:") return null;
    const anchor = el("a", "pj-setup-link", parsed.href);
    anchor.href = parsed.href;
    anchor.target = "_blank";
    anchor.rel = "noopener noreferrer";
    return anchor;
  }

  function row(check) {
    const [mark, kind, label] = MARKS[String(check.ok)] || MARKS.null;
    const item = el("li", "pj-setup-row " + kind);
    const sign = el("span", "pj-setup-mark", mark);
    sign.title = label;
    sign.setAttribute("aria-label", label);
    const words = el("div", "pj-setup-words");
    words.append(el("span", "pj-setup-what", check.what));
    if (check.fix) words.append(el("span", "pj-setup-fix", check.fix));
    const anchor = check.url ? link(check.url) : null;
    if (anchor) words.append(anchor);
    item.append(sign, words);
    return item;
  }

  function paint(report) {
    const missing = report.checks.filter((check) => check.ok === false).length;
    const head = report.ready
      ? "The " + report.tracker + " tracker is set up for Brigade."
      : missing + " thing" + (missing === 1 ? "" : "s") + " to fix before this project can plan.";
    const list = el("ul", "pj-setup-list");
    list.append(...report.checks.map(row));
    $("pj-setup").replaceChildren(el("p", "pj-setup-head " + (report.ready ? "ok" : "bad"), head), list);
    $("pj-setup").hidden = false;
  }

  async function run(projectId) {
    if (projectId === null) return;
    const mine = ++asked;
    const button = $("pj-setup-check");
    const box = $("pj-setup");
    button.disabled = true;
    box.replaceChildren(el("p", "pj-setup-head", "Checking the tracker..."));
    box.hidden = false;
    try {
      const report = await api("GET", "/api/projects/" + encodeURIComponent(projectId) + "/setup-check");
      if (mine === asked) paint(report);
    } catch (error) {
      if (mine === asked) box.replaceChildren(el("p", "pj-setup-head bad", error.message));
    } finally {
      if (mine === asked) button.disabled = false;
    }
  }

  /** A project (or the empty form, `projectId` null) was shown: no report, the button only for a saved one. */
  function reset(projectId) {
    asked += 1;
    $("pj-setup").replaceChildren();
    $("pj-setup").hidden = true;
    $("pj-setup-check").hidden = projectId === null;
    $("pj-setup-check").disabled = false;
  }

  /** `current` gives the id of the project shown, or null. */
  function init(current) {
    $("pj-setup-check").addEventListener("click", () => run(current()));
  }

  return { init, reset };
})();
