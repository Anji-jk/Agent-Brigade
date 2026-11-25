"use strict";
/* The "n / m merged" count of each story in the Orchestrator tab's list. */
window.Brigade = window.Brigade || {};

Brigade.orchCounts = (function () {
  const api = Brigade.orchApi;
  const model = Brigade.orchModel;
  const countsAt = {}; // when each story's n / m was last read

  /** "n / m merged" for each story with a started run: one progress read each. */
  async function read(s, repaint) {
    const now = Date.now();
    for (const story of s.stories) {
      const newest = story.runs[0];
      if (!newest || newest.build_state === "not_started") continue;
      const mine = newest.run_id === s.runId && s.run;
      if (!mine && now - (countsAt[story.key] || 0) < 30000) continue; // others: every 30 s
      try {
        const run = mine ? s.run : await api.progress(newest.run_id);
        s.counts[story.key] = { done: model.merged(run.tasks), total: run.tasks.length };
        countsAt[story.key] = now;
      } catch (error) {
        /* the bar just stays as it was */
      }
    }
    repaint();
  }

  return { read };
})();
