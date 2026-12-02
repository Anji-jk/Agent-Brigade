"use strict";
/*
 * A button that shows it is working: it has the class "spinning" until every piece of work
 * started on it has finished, and always for whole turns, so a quick refresh is still seen
 * and the arrow never stops half-way round. spinner.css draws the turning.
 */
window.Brigade = window.Brigade || {};

Brigade.spin = (function () {
  const TURN = 900; // milliseconds, the same as spinner.css
  const running = new Map(); // button -> {count, began}

  function stop(button, state) {
    if (state.count || running.get(button) !== state) return; // more work started meanwhile
    running.delete(button);
    button.classList.remove("spinning");
  }

  /** `work`: a promise, or anything else when there is nothing to wait for. */
  async function during(button, work) {
    const state = running.get(button) || { count: 0, began: Date.now() };
    running.set(button, state);
    state.count += 1;
    button.classList.add("spinning");
    try {
      await work;
    } finally {
      state.count -= 1;
      const spent = Date.now() - state.began;
      const whole = Math.max(1, Math.ceil(spent / TURN)) * TURN;
      setTimeout(() => stop(button, state), whole - spent);
    }
  }

  return { during };
})();
