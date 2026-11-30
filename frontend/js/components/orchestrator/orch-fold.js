"use strict";
/* The fold button of the Orchestrator tab's stories list. */
window.Brigade = window.Brigade || {};

Brigade.orchFold = (function () {
  const { el } = Brigade.dom;

  /** A fold button on the stories list: collapsed it is a narrow rail, and the choice is remembered. */
  function init() {
    const layout = document.querySelector(".orch-layout");
    const button = el("button", "icon-btn small orch-fold");
    button.type = "button";
    button.append(Brigade.dom.icon("chevron"));
    const set = (collapsed) => {
      layout.classList.toggle("left-closed", collapsed);
      const label = collapsed ? "Show the stories" : "Hide the stories";
      button.title = label;
      button.setAttribute("aria-label", label);
      button.setAttribute("aria-expanded", String(!collapsed));
    };
    let saved = null;
    try {
      saved = localStorage.getItem("brigade.orchLeft");
    } catch (error) {
      /* storage blocked: it just starts open */
    }
    set(saved === "closed");
    button.addEventListener("click", () => {
      const collapsed = !layout.classList.contains("left-closed");
      set(collapsed);
      try {
        localStorage.setItem("brigade.orchLeft", collapsed ? "closed" : "open");
      } catch (error) {
        /* not remembered */
      }
    });
    document.querySelector(".orch-left-head").prepend(button);
  }

  return { init };
})();
