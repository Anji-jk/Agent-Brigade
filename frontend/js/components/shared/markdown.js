"use strict";
/*
 * A small, safe Markdown renderer for chat answers: paragraphs, "-" and numbered lists
 * (indented ones nested by their spaces), "#" headings, tables, ``` code blocks, ">" quotes,
 * divider lines, **bold**, *italic*, `code` and http(s) links.
 * It builds DOM nodes and never uses innerHTML, so text from the agent or from the tracker cannot
 * inject HTML into the page. Anything it does not know is shown as the text it is.
 */
window.Brigade = window.Brigade || {};

Brigade.markdown = (function () {
  const INLINE = /(\*\*[^*]+\*\*|`[^`]+`|\[[^\]]+\]\(https?:\/\/[^\s)]+\)|\*[^*\s][^*]*\*)/g;
  const FENCE = /^\s*```/;
  const DIVIDER = /^\s*([-*_])(\s*\1){2,}\s*$/;
  const ITEM = /^(\s*)(?:[-*]|(\d{1,9})[.)])\s+(.*)$/;
  const HEADING = /^#{1,6}\s+(.*)$/;
  const QUOTE = /^\s*>\s?/;
  const TABLE_RULE = /^\s*\|?\s*:?-+:?\s*(\|\s*:?-+:?\s*)*\|?\s*$/;

  function make(tag, text) {
    const node = document.createElement(tag);
    if (text !== undefined) node.textContent = text;
    return node;
  }

  function token(text) {
    if (text.startsWith("**")) return inline(make("strong"), text.slice(2, -2));
    if (text.startsWith("`")) return make("code", text.slice(1, -1));
    if (text.startsWith("*")) return make("em", text.slice(1, -1));
    const split = text.indexOf("](");
    const link = make("a", text.slice(1, split));
    link.href = text.slice(split + 2, -1); // INLINE lets only http and https through
    link.target = "_blank";
    link.rel = "noopener noreferrer";
    return link;
  }

  function inline(parent, text) {
    let last = 0;
    for (const match of text.matchAll(INLINE)) {
      if (match.index > last) parent.append(text.slice(last, match.index));
      parent.append(token(match[0]));
      last = match.index + match[0].length;
    }
    if (last < text.length) parent.append(text.slice(last));
    return parent;
  }

  /** The cells of a table line. "\|" is a pipe inside a cell, not the end of one. */
  function cells(line) {
    const inner = line.trim().replace(/^\|/, "").replace(/(?<!\\)\|$/, "");
    return inner.split(/(?<!\\)\|/).map((cell) => cell.trim().replace(/\\\|/g, "|"));
  }

  function isTable(lines, at) {
    const rule = lines[at + 1] || "";
    return lines[at].includes("|") && rule.includes("|") && TABLE_RULE.test(rule);
  }

  function tableRow(tag, values, aligns) {
    const row = make("tr");
    values.forEach((value, n) => {
      const cell = inline(make(tag), value);
      if (aligns[n]) cell.style.textAlign = aligns[n];
      row.append(cell);
    });
    return row;
  }

  /** Each block reader returns [node, the index of the first line after it]. */
  function table(lines, at) {
    const head = cells(lines[at]);
    const aligns = cells(lines[at + 1]).map((rule) =>
      rule.endsWith(":") ? (rule.startsWith(":") ? "center" : "right") : "",
    );
    const node = make("table");
    const thead = make("thead");
    thead.append(tableRow("th", head, aligns));
    const body = make("tbody");
    let next = at + 2;
    for (; next < lines.length && lines[next].includes("|"); next++) {
      const values = cells(lines[next]);
      while (values.length < head.length) values.push("");
      // A row with too many cells keeps them all: the extra ones join the last column.
      values.push(values.splice(head.length - 1).join(" | "));
      body.append(tableRow("td", values, aligns));
    }
    node.append(thead, body);
    const scroller = make("div"); // a wide table scrolls inside the bubble
    scroller.className = "md-table";
    scroller.append(node);
    return [scroller, next];
  }

  function codeBlock(lines, at) {
    let end = at + 1;
    while (end < lines.length && !FENCE.test(lines[end])) end++;
    const pre = make("pre");
    pre.append(make("code", lines.slice(at + 1, end).join("\n")));
    return [pre, end + 1];
  }

  function quote(lines, at) {
    let end = at;
    while (end < lines.length && QUOTE.test(lines[end])) end++;
    const node = make("blockquote");
    node.append(...render(lines.slice(at, end).map((l) => l.replace(QUOTE, "")).join("\n")).childNodes);
    return [node, end];
  }

  function block(lines, at) {
    if (FENCE.test(lines[at])) return codeBlock(lines, at);
    if (QUOTE.test(lines[at])) return quote(lines, at);
    if (DIVIDER.test(lines[at])) return [make("hr"), at + 1];
    if (isTable(lines, at)) return table(lines, at);
    const heading = HEADING.exec(lines[at]);
    return heading ? [inline(make("h3"), heading[1]), at + 1] : null;
  }

  /** Add a list line to the open lists, opening a nested or a new list as it needs. */
  function addItem(root, lists, [, indent, number, text]) {
    const depth = indent.replace(/\t/g, "  ").length;
    const tag = number === undefined ? "ul" : "ol";
    while (lists.length && lists[lists.length - 1].depth > depth) lists.pop();
    let list = lists[lists.length - 1];
    if (list && list.depth === depth && list.element.localName !== tag) {
      lists.pop();
      list = lists[lists.length - 1];
    }
    if (!list || list.depth < depth) {
      const element = make(tag);
      if (tag === "ol" && Number(number) !== 1) element.start = Number(number);
      const parent = list ? list.element.lastElementChild || list.element : root;
      parent.append(element);
      list = { depth, element };
      lists.push(list);
    }
    list.element.append(inline(make("li"), text));
  }

  function render(text) {
    const root = make("div");
    root.className = "md";
    const lines = String(text || "").split("\n").map((line) => line.replace(/\s+$/, ""));
    let paragraph = null;
    let lists = []; // [{depth, element}]

    for (let at = 0; at < lines.length; ) {
      const line = lines[at];
      const found = line.trim() ? block(lines, at) : null;
      const item = found ? null : ITEM.exec(line);
      if (found || item || !line.trim()) paragraph = null;
      if (!item) lists = [];
      if (found) {
        root.append(found[0]);
        at = found[1];
        continue;
      }
      if (item) {
        addItem(root, lists, item);
      } else if (line.trim()) {
        if (paragraph) paragraph.append(make("br"));
        else root.append((paragraph = make("p")));
        inline(paragraph, line.trim());
      }
      at++;
    }
    return root;
  }

  return { render };
})();
