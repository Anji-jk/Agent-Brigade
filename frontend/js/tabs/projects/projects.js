"use strict";
/*
 * The Projects tab: the list of projects and the form that adds or edits one. Talks to
 * /api/projects (backend/api/projects.py), which checks the folder, the branch and the key. The Tracker select decides which fields show
 * (Brigade.projectTracker); a field the tracker does not use is not sent.
 * The tab opens on an empty form. A project picked from the list is read-only until
 * Update Project is pressed; its Check setup button is Brigade.projectSetup.
 * An empty status name or limit is sent as null: the shared default then applies, and the
 * field shows that default as its placeholder.
 */
window.Brigade = window.Brigade || {};

Brigade.projectsTab = (function () {
  const { $, el, icon, api } = Brigade.dom;
  const tracker = Brigade.projectTracker;
  const TEXTS = tracker.statuses;
  const NUMBERS = ["max_retries", "max_parallel", "test_timeout"];
  const DEFAULTED = ["docs_dir", "jira_site_url"]; // also empty for the .env value
  // editing: the project shown, or null while adding one; open: the fields take typing;
  // shown: moves with every form drawn, so a late folder answer is not written into another one
  const s = { trackers: ["jira"], editing: null, open: true, defaults: {}, needle: "", syncTouched: false, ready: false, shown: 0 };

  const field = (name) => $("pj-" + name);
  const saved = () => Brigade.projects.list().find((p) => p.id === s.editing) || null;

  function say(text, bad) {
    const box = $("pj-message");
    box.textContent = text || "";
    box.hidden = !text;
    box.classList.toggle("bad", Boolean(bad));
  }

  function card(project) {
    const item = el("li");
    const button = el("button", "pj-card" + (project.id === s.editing ? " current" : ""));
    button.type = "button";
    const active = Boolean(project.local_path && project.tracker_key);
    const state = el("span", "pj-state" + (active ? " active" : ""), (active ? "Active" : "Draft") + " · " + tracker.name(project.tracker));
    const words = el("span", "pj-words");
    words.append(el("b", "", project.name), state);
    button.append(icon("code"), words, el("span", "pj-id", "PRO-" + project.id));
    button.addEventListener("click", () => show(project.id));
    item.append(button);
    return item;
  }

  function paintList() {
    const needle = s.needle.trim().toLowerCase();
    const shown = Brigade.projects.list().filter((p) => (p.name + " PRO-" + p.id).toLowerCase().includes(needle));
    $("pj-list").replaceChildren(...shown.map(card));
    $("pj-none").hidden = shown.length > 0;
  }

  /** The branch dropdown for the folder typed; `chosen` stays offered even if it is not listed. */
  async function loadBranches(folder, chosen) {
    let names = [];
    if (folder) {
      try {
        names = (await api("GET", "/api/projects/branches?folder=" + encodeURIComponent(folder))).branches;
        if (folder !== field("local_path").value.trim()) return;
      } catch (error) {
        if (folder !== field("local_path").value.trim()) return;
        say(error.message, true);
      }
    }
    if (chosen && !names.includes(chosen)) names = [chosen, ...names];
    field("base_branch").replaceChildren(...names.map((name) => new Option(name, name)));
    field("base_branch").value = chosen || (names.includes("main") ? "main" : names[0] || "");
  }

  /** The form for `id`, read-only unless `open`; an empty form to add one when `id` is null. */
  function show(id, open) {
    s.editing = id;
    s.open = id === null || Boolean(open);
    s.syncTouched = false;
    s.shown += 1;
    const project = saved();
    const value = (name) => (project && project[name] !== null ? project[name] : "");
    for (const name of ["name", "local_path", "tracker_key", "repository", "board_number", ...DEFAULTED, ...TEXTS, ...NUMBERS]) field(name).value = value(name);
    field("tracker").value = project ? project.tracker : s.trackers[0];
    tracker.paint(field("tracker").value);
    const sync = project && project.jira_sync !== null ? project.jira_sync : s.defaults.jira_sync;
    field("jira_sync").checked = Boolean(sync);
    paintSync();
    paintMode(project);
    Brigade.projectSetup.reset(id);
    say("");
    loadBranches(value("local_path"), value("base_branch"));
    paintList();
  }

  /** The folder window of this computer (the server opens it: a page cannot read full paths). */
  async function browse() {
    const asked = s.shown;
    const button = $("pj-browse");
    button.disabled = true;
    say("Choose the folder in the window that opened. It may be behind the browser.");
    try {
      const { folder } = await api("POST", "/api/projects/folder", { start: field("local_path").value.trim() });
      if (asked !== s.shown) return;
      say("");
      if (!folder) return;
      field("local_path").value = folder;
      loadBranches(folder, "");
    } catch (error) {
      if (asked === s.shown) say(error.message, true);
    } finally {
      button.disabled = false;
    }
  }

  function paintMode(project) {
    $("pj-fields").disabled = !s.open;
    $("pj-edit").hidden = s.open;
    $("pj-cancel").hidden = !s.open;
    $("pj-save").hidden = !s.open;
    $("pj-save").textContent = project ? "Save Changes →" : "Save Project →";
    $("pj-title").textContent = !project ? "Add Project" : s.open ? "Edit Project" : project.name;
    $("pj-sub").textContent = s.open
      ? "Configure your project details and set up the execution plan."
      : "Press Update Project to change these settings.";
  }

  const paintSync = () => ($("pj-sync-word").textContent = field("jira_sync").checked ? "Yes" : "No");

  /**
   * What the form holds, as the API takes it. The fields of the other tracker are left out: a Jira
   * project sends no repository (the saved one is kept), a GitHub project no Jira site or status.
   */
  function body() {
    const text = (name) => field(name).value.trim();
    const kind = field("tracker").value;
    const sync = s.syncTouched ? field("jira_sync").checked : saved() ? saved().jira_sync : null;
    const data = {
      name: text("name"),
      local_path: text("local_path"),
      base_branch: field("base_branch").value,
      tracker: kind,
      tracker_key: text("tracker_key"),
      docs_dir: text("docs_dir") || null,
      ...tracker.body(kind, text, sync),
    };
    for (const name of NUMBERS) data[name] = text(name) ? Number(text(name)) : null;
    return data;
  }

  async function save(event) {
    event.preventDefault();
    const kind = field("tracker").value;
    const wrong = [...NUMBERS, ...tracker.numbers(kind)].map(field).find((input) => !input.checkValidity());
    if (wrong) return say(wrong.closest("label").firstElementChild.textContent + ": " + wrong.validationMessage, true);
    const data = body();
    const missing = [
      !data.name && "Name",
      !data.local_path && "folder",
      !data.base_branch && "base branch",
      !data.tracker_key && tracker.keyName(kind),
      ...tracker.lacking(kind, data),
    ].filter(Boolean);
    if (missing.length) return say("Needed: " + missing.join(", ") + ".", true);
    const button = $("pj-save");
    button.disabled = true;
    try {
      const url = s.editing === null ? "/api/projects" : "/api/projects/" + s.editing;
      const project = await api(s.editing === null ? "POST" : "PUT", url, data);
      await Brigade.projects.load(); // every tab's dropdown gets the new list
      show(project.id);
      say("Saved " + project.name + ".");
    } catch (error) {
      say(error.message, true);
    } finally {
      button.disabled = false;
    }
  }

  function toggleList() {
    const closed = $("projects").classList.toggle("list-closed");
    $("pj-fold").setAttribute("aria-expanded", String(!closed));
    remember("brigade.projectList", closed ? "closed" : "open");
  }

  async function init() {
    $("pj-form").addEventListener("submit", save);
    $("pj-add").addEventListener("click", () => show(null));
    $("pj-edit").addEventListener("click", () => {
      show(s.editing, true);
      field("name").focus();
    });
    $("pj-cancel").addEventListener("click", () => show(s.editing));
    $("pj-browse").addEventListener("click", browse);
    $("pj-fold").addEventListener("click", toggleList);
    Brigade.projectSetup.init(() => s.editing);
    if (recall("brigade.projectList") === "closed") toggleList();
    $("pj-search").addEventListener("input", (event) => {
      s.needle = event.target.value;
      paintList();
    });
    field("local_path").addEventListener("change", () => {
      say("");
      loadBranches(field("local_path").value.trim(), "");
    });
    field("tracker").addEventListener("change", () => tracker.paint(field("tracker").value));
    field("jira_sync").addEventListener("change", () => {
      s.syncTouched = true;
      paintSync();
    });
    try {
      s.defaults = await api("GET", "/api/projects/defaults");
    } catch (error) {
      return say(error.message, true);
    }
    s.trackers = s.defaults.trackers;
    tracker.fill(s.trackers);
    for (const name of [...DEFAULTED, ...TEXTS, ...NUMBERS]) field(name).placeholder = s.defaults[name] || field(name).placeholder;
    $("pj-site-need").hidden = Boolean(s.defaults.jira_site_url); // needed when .env names none
    s.ready = true;
    show(null);
  }

  /** The tab was opened again: start from the empty form. */
  const open = () => s.ready && show(null);

  return { init, open };
})();
