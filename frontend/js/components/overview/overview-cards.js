"use strict";
/* The Overview's top cards and the slim row of facts under them. */
window.Brigade = window.Brigade || {};

Brigade.overviewCards = (function () {
  const { el, icon } = Brigade.dom;
  const model = Brigade.overviewModel;

  /** A bar with its percentage at the right, for a card that measures a part of a whole. */
  function meter(share) {
    const percent = Math.round(share * 100) + "%";
    const box = el("div", "ov-meter");
    const track = el("span", "ov-meter-track");
    const fill = el("span", "ov-meter-fill");
    fill.style.width = percent;
    track.append(fill);
    box.append(track, el("b", "", percent));
    return box;
  }

  function card(one) {
    const box = el("div", "ov-card" + (one.wave ? " ov-card-wave" : ""));
    const head = el("div", "ov-card-head");
    head.append(icon(one.icon), el("span", "muted small", one.title));
    box.append(head, el("b", "ov-value", one.value), el("span", "muted small", one.sub));
    if (one.note) box.append(el("span", "ov-note", one.note));
    if (one.share !== undefined) box.append(meter(one.share));
    return box;
  }

  function render(cardsBox, factsBox, data) {
    cardsBox.replaceChildren(...model.cards(data).map(card));
    factsBox.replaceChildren(
      ...model.facts(data).map(([name, text]) => {
        const item = el("span", "ov-fact");
        item.append(el("b", "", name + ": "), document.createTextNode(text));
        return item;
      }),
    );
  }

  return { render };
})();