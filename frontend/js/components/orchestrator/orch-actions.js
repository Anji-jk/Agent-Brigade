"use strict";
/* The buttons of a run and of a task: ask first where needed, then call the API. */
window.Brigade = window.Brigade || {};

Brigade.orchActions = (function () {
  /** `s` is the tab's state; `task`, `guarded` and `notice` are how the tab reads and reports. */
  function create({ s, task, guarded, notice }) {
    const { el } = Brigade.dom;
    const api = Brigade.orchApi;

    async function confirm(title, text, label) {
      const body = el("div", "popup-body");
      body.append(el("p", "", text));
      const popup = Brigade.popup.open({ title, iconName: "warn", body, buttons: [{ label, value: "yes", kind: "primary" }, { label: "Back", value: "no" }] });
      return (await popup.closed) === "yes";
    }

    const startRun = async () => {
      const budget = s.run.budget != null ? "Budget stored on this run: " + Brigade.orchStories.money(s.run.budget) + "." : "This run has no budget.";
      if (await confirm("Start building " + s.run.story_key + "?", budget + " Closing this window starts nothing.", "Start")) {
        guarded(() => api.start(s.runId));
      }
    };
    const cancelTask = async () => {
      const text = "Cancel " + s.task + "? A cancelled task cannot be continued.";
      if (await confirm("Cancel task?", text, "Cancel Task")) guarded(() => api.cancelTask(s.runId, s.task));
    };
    const say = async (call) => {
      const answer = await guarded(call);
      if (answer && answer.detail) notice(answer.detail);
    };
    const act = {
      start: startRun,
      stopAll: () => say(() => api.stopAll(s.runId)),
      continueAll: () => say(() => api.continueAll(s.runId)),
    };
    const needAttention = async () => {
      const t = task();
      if (!t || !t.attention) return;
      const key = t.key;
      const answer = await Brigade.orchAttention.open(t);
      if (!answer) return;
      say(() => (answer.retry ? api.retryTask : api.resumeTask)(s.runId, key, answer.message));
    };
    const taskAct = {
      attention: needAttention,
      continue: () => say(() => api.continueTask(s.runId, s.task)),
      stop: () => say(() => api.stopTask(s.runId, s.task)),
      cancel: cancelTask,
    };
    return { startRun, act, taskAct };
  }

  return { create };
})();
