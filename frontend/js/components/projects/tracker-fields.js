"use strict";
/*
 * The Projects form's tracker choice: which fields a tracker uses, what they are called, and the
 * part of the request body that belongs to the tracker. A field the tracker does not use is hidden
 * and left out of the body, so a GitHub project never sends a Jira site. The status names belong
 * to both: a Jira workflow and a GitHub board's Status field can each be renamed.
 */
window.Brigade = window.Brigade || {};

Brigade.projectTracker = (function () {
  const { $ } = Brigade.dom;
  const NAMES = { jira: "Jira", github: "GitHub" };
  const STATUSES = ["status_todo", "status_in_progress", "status_in_review", "status_done", "status_error"];
  const KEY = "Key code"; // a Jira project key or a GitHub key code: the front of every item key
  const EXAMPLE = "Key code, e.g. SMT";
  const NOTES = {
    jira: "The Jira email and token stay in .env, so that account must be able to open every project's site.",
    github: "The GitHub token stays in .env, so that token must be able to open every project's repository and board.",
  };

  const name = (tracker) => NAMES[tracker] || tracker;

  /** The choices of the Tracker select, as the server lists them. */
  function fill(trackers) {
    $("pj-tracker").replaceChildren(...trackers.map((t) => new Option(name(t), t)));
  }

  /** Shows the fields `tracker` uses and the words that name it. */
  function paint(tracker) {
    for (const node of document.querySelectorAll("#pj-fields [data-for]")) node.hidden = node.dataset.for !== tracker;
    $("pj-key-label").textContent = KEY;
    $("pj-tracker_key").placeholder = EXAMPLE;
    $("pj-note").textContent = NOTES[tracker] || "";
  }

  /** The part of the request body the tracker owns; `sync` is the "Update the tracker during builds" switch as it is to be sent. */
  function body(tracker, text, sync) {
    const data =
      tracker === "github"
        ? { repository: text("repository"), board_number: text("board_number") ? Number(text("board_number")) : null }
        : { jira_site_url: text("jira_site_url") || null, board_number: null }; // a Jira project has no board; its repository is kept
    data.jira_sync = sync;
    for (const field of STATUSES) data[field] = text(field) || null;
    return data;
  }

  /** The names of the tracker's own number fields, for the form's range checks. */
  const numbers = (tracker) => (tracker === "github" ? ["board_number"] : []);

  /** What the tracker needs that the form lacks, as words for the message. */
  function lacking(tracker, data) {
    return tracker === "github" ? [!data.repository && "repository", !data.board_number && "Project number"].filter(Boolean) : [];
  }

  return { name, fill, paint, body, numbers, lacking, statuses: STATUSES, keyName: () => KEY };
})();
