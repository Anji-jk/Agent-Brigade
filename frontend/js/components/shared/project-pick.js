"use strict";
/*
 * The project the page works on: one choice, shown by a dropdown in every tab's header and
 * remembered in the browser. A tab asks query() for its URLs, hears onChange() when the choice
 * moves, and drops an answer whose project is no longer current().
 */
window.Brigade = window.Brigade || {};

Brigade.projects = (function () {
  const { el, api } = Brigade.dom;
  const KEY = "brigade.project";
  const selects = [];
  const heard = [];
  let list = [], id = null, locked = false, loaded = false;
  let sharedSite = ""; // .env's Jira site, for a project with none of its own

  function paint() {
    for (const select of selects) {
      select.replaceChildren(
        ...list.map((project) => {
          const option = el("option", "", project.name);
          option.value = project.id;
          option.title = project.local_path;
          return option;
        }),
      );
      if (id !== null) select.value = String(id);
      select.disabled = locked;
    }
  }

  /** Take `next` as the project; false when it may not move now. */
  function choose(next) {
    if (next === id) return true;
    if (locked || !list.some((project) => project.id === next)) return false;
    id = next;
    remember(KEY, String(id));
    paint();
    heard.forEach((listener) => listener(id));
    return true;
  }

  async function load() {
    list = await api("GET", "/api/projects");
    const wanted = loaded ? id : Number(recall(KEY));
    const next = list.some((p) => p.id === wanted) ? wanted : list.length ? list[0].id : null;
    const moved = loaded && next !== id;
    id = next;
    loaded = true;
    paint();
    if (moved) heard.forEach((listener) => listener(id));
    return list;
  }

  function mount(select) {
    selects.push(select);
    select.addEventListener("change", () => choose(Number(select.value)));
    paint();
  }

  return {
    load,
    mount,
    choose,
    current: () => id,
    shareSite: (site) => (sharedSite = site || ""),
    /** What the page calls the selected project's tracker: "Jira", "GitHub", or "the tracker". */
    trackerName: () => {
      const tracker = (list.find((p) => p.id === id) || {}).tracker;
      return tracker ? Brigade.projectTracker.name(tracker) : "the tracker";
    },
    jiraSite: () => (list.find((p) => p.id === id) || {}).jira_site_url || sharedSite,
    list: () => list,
    query: (url) => (id === null ? url : url + (url.includes("?") ? "&" : "?") + "project=" + id),
    onChange: (listener) => heard.push(listener),
    lock: (on) => {
      locked = on;
      for (const select of selects) select.disabled = on;
    },
  };
})();
