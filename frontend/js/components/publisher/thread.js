"use strict";
/*
 * The conversation on the page: the user's and the Publisher's bubbles, notices, the working
 * indicator and a plan inside a bubble. It draws; the Publisher tab decides what to draw.
 */
window.Brigade = window.Brigade || {};

Brigade.thread = (function () {
  const { $, el, icon, when } = Brigade.dom;
  const context = { initials: "?" };
  const WITHDRAWN = "Withdrawn: a new message was sent after this proposal.";

  function setContext(initials) {
    context.initials = initials || "?";
  }

  function scrollDown() {
    const thread = $("thread");
    thread.scrollTop = thread.scrollHeight;
  }

  function clearThread() {
    $("thread").replaceChildren($("thread-empty") || el("p"));
    $("thread-empty").hidden = false;
  }

  function add(node) {
    $("thread-empty").hidden = true;
    $("thread").append(node);
    scrollDown();
    return node;
  }

  function fileChip(file) {
    const chip = el(file.url ? "a" : "span", "file-chip");
    chip.append(icon("file"), file.name);
    if (file.url) {
      chip.href = file.url;
      chip.download = file.name;
      chip.title = "Download " + file.name;
    }
    return chip;
  }

  function userBubble(text, files, timestamp) {
    const row = el("div", "msg msg-user");
    const bubble = el("div", "bubble");
    if (text) bubble.append(el("div", "text", text));
    if (files && files.length) {
      const chips = el("div", "chips");
      files.forEach((f) => chips.append(fileChip(f)));
      bubble.append(chips);
    }
    bubble.append(el("div", "time", when(timestamp)));
    row.append(bubble, el("span", "avatar small", context.initials));
    return add(row);
  }

  function publisherBubble(text, timestamp) {
    const row = el("div", "msg msg-publisher");
    const avatar = el("span", "bot");
    avatar.append(icon("bot"));
    const bubble = el("div", "bubble");
    if (text) bubble.append(Brigade.markdown.render(text));
    const time = el("div", "time", when(timestamp));
    bubble.append(time);
    row.append(avatar, bubble);
    add(row);
    return { bubble, time };
  }

  function notice(bubble, kind, lines, before) {
    const box = el("div", "status status-" + kind);
    box.append(icon(kind === "ok" ? "check" : "x"));
    const body = el("div");
    lines.forEach((line) => body.append(typeof line === "string" ? el("div", "", line) : line));
    box.append(body);
    bubble.insertBefore(box, before || null);
    return box;
  }

  function createdLinks(created, label) {
    const line = el("div");
    line.append(label || "Created in " + Brigade.projects.trackerName() + ": ");
    created.forEach((item, n) => {
      if (n) line.append(", ");
      const link = el("a", "", item.key);
      link.href = item.url;
      link.target = "_blank";
      link.rel = "noopener";
      line.append(link);
    });
    return line;
  }

  function linkItem(key) {
    const site = Brigade.projects.jiraSite();
    return { key, url: site ? site + "/browse/" + key : "#" };
  }

  /** What publishing did: links to what was written; every step too if it did not all work. */
  function outcome(bubble, time, createdKeys, result, ok) {
    const steps = (result && result.steps) || [];
    const edited = steps.filter((s) => s.action === "edit" && s.status === "done").map((s) => s.key);
    const lines = [];
    if (createdKeys.length) lines.push(createdLinks(createdKeys.map((key) => linkItem(key))));
    if (edited.length) lines.push(createdLinks(edited.map((key) => linkItem(key)), "Edited in " + Brigade.projects.trackerName() + ": "));
    if (lines.length) notice(bubble, ok ? "ok" : "error", lines, time);
    if (!result || (!result.error && !(result.mismatches || []).length)) return;
    const report = steps.map((s) => s.status + ": " + s.action + " " + (s.key || s.parent) + " " + s.summary);
    notice(bubble, "error", [result.error, ...(result.mismatches || []), ...report].filter(Boolean), time);
  }

  /** A plan inside a Publisher bubble, with Confirm while it is the open proposal. */
  function showPlan(bubble, time, plan, options, onConfirm) {
    const tree = Brigade.planTree.render(plan, options.keys || null, Brigade.projects.jiraSite());
    bubble.insertBefore(tree, time);
    if (options.keys) {
      const result = plan && plan.result;
      outcome(bubble, time, options.keys, result, !result || (!result.error && !result.mismatches.length));
      return;
    }
    if (!options.open && !options.withdrawn) return;
    const asking = ((plan && plan.questions) || []).length > 0;
    const changing = ((plan && plan.stories) || []).length + ((plan && plan.updates) || []).length > 0;
    if (!asking && !changing) {
      bubble.insertBefore(el("div", "muted", "Nothing to publish: " + Brigade.projects.trackerName() + " already covers this."), time);
      return;
    }
    const bar = el("div", "confirm-bar");
    if (options.withdrawn) {
      bar.append(el("span", "muted", WITHDRAWN));
      bubble.insertBefore(bar, time);
      return;
    }
    const button = el("button", "confirm" + (asking ? " blocked" : ""), "Confirm and publish to " + Brigade.projects.trackerName());
    button.type = "button";
    button.disabled = asking;
    const summary = asking ? "Answer the open questions first." : Brigade.planTree.counts(plan);
    bar.append(el("span", "muted", summary), button);
    bubble.insertBefore(bar, time);
    button.addEventListener("click", () => onConfirm(bubble, time, plan, bar, tree));
  }

  function working() {
    const row = el("div", "msg msg-publisher working");
    const avatar = el("span", "bot");
    avatar.append(icon("bot"));
    const bubble = el("div", "bubble");
    bubble.append(el("span", "dots"), el("span", "muted", "Publisher is working. This usually takes 20 to 60 seconds."));
    row.append(avatar, bubble);
    return add(row);
  }

  /** Draw a saved chat again: its messages, then each plan with what Confirm created. */
  function replay(chat, onConfirm) {
    clearThread();
    const records = chat.records.map((r) => ({ sig: Brigade.planTree.signature(r.plan), record: r }));
    const used = new Set();
    const openSig = chat.proposal ? Brigade.planTree.signature(chat.proposal) : null;
    // The open proposal is the newest reply that matches it: two replies can hold equal plans.
    const openAt = chat.bubbles.reduce(
      (found, b, n) => (b.plan && openSig && Brigade.planTree.signature(b.plan) === openSig ? n : found),
      -1,
    );

    chat.bubbles.forEach((bubble, at) => {
      if (bubble.role === "user") {
        userBubble(bubble.text, bubble.files, bubble.timestamp);
        return;
      }
      const shown = publisherBubble(bubble.text, bubble.timestamp);
      if (!bubble.plan) return;
      const sig = Brigade.planTree.signature(bubble.plan);
      const match = records.find((r) => r.sig === sig && !used.has(r.record.record_id));
      if (match) {
        used.add(match.record.record_id);
        showPlan(shown.bubble, shown.time, match.record.plan, { keys: match.record.created_keys }, onConfirm);
      } else {
        const open = at === openAt; // the stored proposal also has the old text to show
        const plan = open ? chat.proposal : bubble.plan;
        showPlan(shown.bubble, shown.time, plan, { open, withdrawn: !open }, onConfirm);
      }
    });
    if (!chat.transcript_available) {
      const { bubble, time } = publisherBubble(
        "Claude Code has removed this conversation's messages (it keeps them for 30 days by default). What was created is kept by Brigade:",
      );
      for (const record of chat.records) {
        showPlan(bubble, time, record.plan, { keys: record.created_keys }, onConfirm);
      }
      if (chat.files.length) {
        const chips = el("div", "chips");
        chat.files.forEach((f) => chips.append(fileChip(f)));
        bubble.insertBefore(chips, time);
      }
    } else {
      for (const record of records) {
        if (!used.has(record.record.record_id)) {
          const { bubble, time } = publisherBubble("Created after Confirm:", record.record.confirmed_at);
          showPlan(bubble, time, record.record.plan, { keys: record.record.created_keys }, onConfirm);
        }
      }
    }
  }

  return {
    setContext,
    clearThread,
    WITHDRAWN,
    scrollDown,
    userBubble,
    publisherBubble,
    notice,
    createdLinks,
    outcome,
    showPlan,
    working,
    fileChip,
    replay,
  };
})();
