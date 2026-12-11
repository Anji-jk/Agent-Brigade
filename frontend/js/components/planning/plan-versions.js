"use strict";
/*
 * The plans inside one run. A run that got new sub-tasks has a first plan and one plan per
 * addition: while an addition waits they come as run.earlier_plan and run.plan, and after
 * approval they are one plan.json whose `additions` say which tasks came when. Each entry is
 * { id, label, run }, where `run` is what the plan screen draws. A run with one plan gives [].
 * Each plan is named by the run id and its number: v1 is the first, v2 the first addition.
 */
window.Brigade = window.Brigade || {};

Brigade.planVersions = (function () {
  /* "20261208-fbdd v2", the run id shortened as on the buttons for a story's runs. */
  const name = (run, number) => run.run_id.replace(run.story_key + "-", "") + " v" + number;

  /* `plan` cut down to the tasks in `keys`; `batch` is its addition, or null for the first plan. */
  function part(plan, keys, batch) {
    const has = (link) => keys.has(link.subtask);
    const approval = plan.approval || {};
    return {
      ...plan,
      tasks: plan.tasks.filter((task) => keys.has(task.jira_key)),
      summary: batch ? batch.summary : plan.summary,
      planner: batch ? batch.planner : plan.planner,
      approval: {
        ...approval,
        approved_at: batch ? batch.approved_at : null,
        jira_links: (approval.jira_links || []).filter(has),
        written: (approval.written || []).filter(has),
        already_in_jira: (approval.already_in_jira || []).filter(has),
      },
      // The budget is the whole run's, and "Understood" was written for the first plan.
      config: { ...plan.config, part: batch ? "added" : "first" },
    };
  }

  /* One entry for the first plan and one for each addition already in `plan`. */
  function split(run, plan) {
    const batches = plan.additions || [];
    const later = new Set(batches.flatMap((batch) => batch.tasks));
    const first = new Set(plan.tasks.map((task) => task.jira_key).filter((key) => !later.has(key)));
    const entry = (id, number, shown) => ({
      id,
      label: name(run, number) + " (" + shown.tasks.length + ")",
      run: { ...run, status: "approved", plan: shown, task_limits_usd: null },
    });
    if (!batches.length) return [entry("first", 1, plan)];
    return [
      entry("first", 1, part(plan, first, null)),
      ...batches.map((batch, i) => entry("added-" + i, i + 2, part(plan, new Set(batch.tasks), batch))),
    ];
  }

  function list(run) {
    if (!run || !run.plan) return [];
    if (run.earlier_plan) {
      const earlier = split(run, run.earlier_plan);
      const label = name(run, earlier.length + 1) + " (" + run.plan.tasks.length + "), waiting";
      return [...earlier, { id: "waiting", label, run }];
    }
    if (!(run.plan.additions || []).length) return [];
    const all = { id: "all", label: "All tasks (" + run.plan.tasks.length + ")", run };
    return [all, ...split(run, run.plan)];
  }

  /** The entry to show: the one picked, else the waiting plan or all tasks. */
  function shown(versions, id) {
    return versions.find((v) => v.id === id) || versions.find((v) => v.id === "waiting" || v.id === "all") || null;
  }

  return { list, shown };
})();
