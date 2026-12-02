"use strict";
/* The Planner's evidence and the Plan Reviewer's result on the Planning screen. Every word from
   a plan is shown as text. A plan saved without them (an older plan) gets nothing extra. */
window.Brigade = window.Brigade || {};

Brigade.planReport = (function () {
  const { el } = Brigade.dom;
  const DECISIONS = { reuse: "REUSE", extend: "EXTEND", new: "CREATE NEW" };
  const STATUSES = { done: "DONE", partly: "PARTLY", not_done: "NOT DONE" };

  const row = (label, content) => Brigade.planTask.row(label, content);
  const named = (item) => item.name + " (" + item.path + ")";
  const said = (objection) => objection.finding + (objection.suggestion ? " -> " + objection.suggestion : "");
  const tag = (text, kind) => el("span", "pl-tag " + kind, text);

  /** A block that opens on a click, so long evidence does not fill the card. */
  function details(title, lines) {
    const box = el("details", "pl-details");
    box.append(el("summary", "", title));
    for (const line of lines) box.append(el("div", "", line));
    return box;
  }

  function openCount(review) {
    const inTasks = (review.reviews || []).reduce((sum, entry) => sum + entry.objections.length, 0);
    return inTasks + (review.plan_objections || []).length;
  }

  function banner(review) {
    let kind = "pl-ok";
    let title = "Agreed by the Plan Reviewer";
    let text = review.revisions ? "After " + Brigade.planView.plural(review.revisions, "revision") + "." : "";
    if (review.status === "objections") {
      kind = "pl-attention";
      title = "Needs your attention: " + Brigade.planView.plural(openCount(review), "open objection");
      text = review.reason || "You can approve the plan as it is, or re-plan.";
    } else if (review.status === "not_reviewed") {
      kind = "pl-attention";
      title = "Not reviewed";
      text = review.reason;
    }
    const box = el("div", "pl-banner " + kind);
    box.append(el("b", "", title));
    if (text) box.append(el("div", "", text));
    if (review.summary) box.append(details("Reviewer's summary (opened " + Brigade.planView.plural((review.read || []).length, "file") + ")", [review.summary]));
    return box;
  }

  /** The review result, the requirement as understood, guide gaps and plan-wide objections. */
  function overview(plan) {
    const report = plan.context_report;
    if (!report) return [];
    const review = plan.review;
    const nodes = review ? [banner(review)] : [];
    const box = el("section", "pl-context");
    const told = report.understanding;
    box.append(row("Understood", told.summary));
    if ((told.assumptions || []).length) box.append(row("Assumes", told.assumptions));
    const gaps = [
      ...(report.guide_found === false ? ["This project has no CLAUDE.md."] : []),
      ...(report.guide_gaps || []),
      ...((review && review.guide_gaps) || []),
    ];
    if (gaps.length) box.append(row("Guide gaps", [...new Set(gaps)]));
    for (const objection of (review && review.plan_objections) || []) {
      box.append(row("Objection", [tag(objection.id, "pl-bad-tag"), said(objection)]));
      if (objection.evidence.length) box.append(row("", details("Evidence", objection.evidence.map(named))));
    }
    box.append(row("Files read", details(Brigade.planView.plural(report.read.length, "file"), report.read)));
    nodes.push(box);
    return nodes;
  }

  function coverage(entry, criteria) {
    return entry.criteria.map((item) => {
      const block = el("div", "pl-item");
      const head = el("div", "");
      head.append(tag(STATUSES[item.status], "pl-" + item.status), " " + item.number + ". " + (criteria[item.number - 1] || ""));
      block.append(head);
      if (item.remaining) block.append(el("div", "", "Remaining: " + item.remaining));
      if (item.evidence.length) block.append(details("Evidence", item.evidence.map(named)));
      return block;
    });
  }

  function actions(entry) {
    return entry.actions.map((action) => {
      const block = el("div", "pl-item");
      const head = el("div", "");
      head.append(tag(DECISIONS[action.decision], "pl-decision"), " " + action.what);
      block.append(head, el("div", "", "Why: " + action.why));
      for (const item of action.existing) {
        block.append(el("div", "", "Existing: " + named(item)));
        if (item.why_not) block.append(el("div", "", "Why not: " + item.why_not));
      }
      if (action.files.length) block.append(Brigade.planTask.badges(action.files));
      return block;
    });
  }

  function reviewerRows(key, review) {
    const objections = (review.reviews || []).filter((entry) => entry.key === key).flatMap((entry) => entry.objections);
    const rows = [];
    for (const objection of objections) {
      const block = el("div", "pl-item");
      const head = el("div", "");
      head.append(tag("OBJECTION " + objection.id, "pl-bad-tag"), " " + said(objection));
      block.append(head);
      if (objection.evidence.length) block.append(details("Evidence", objection.evidence.map(named)));
      rows.push(block);
    }
    if (!objections.length && review.status !== "not_reviewed") rows.push(el("div", "", "No objection."));
    const answered = (review.responses || [])
      .filter((item) => item.key === key)
      .map((item) => item.id + " " + item.action + ": " + item.finding + " - " + item.explanation);
    return [
      ...(rows.length ? [row("Reviewer", rows)] : []),
      ...(answered.length ? [row("Answered", answered)] : []),
    ];
  }

  /** One sub-task's coverage, actions and review: {nodes, objected}, or null. */
  function task(plan, one) {
    const report = plan.context_report;
    const entry = report && report.tasks.find((each) => each.key === one.jira_key);
    if (!entry) return null;
    const nodes = [row("Done so far", coverage(entry, one.acceptance_criteria))];
    if (entry.actions.length) nodes.push(row("Will do", actions(entry)));
    const review = plan.review;
    if (review) nodes.push(...reviewerRows(one.jira_key, review));
    const objected = Boolean(review && (review.reviews || []).some((each) => each.key === one.jira_key && each.objections.length));
    return { nodes, objected };
  }

  return { overview, task };
})();
