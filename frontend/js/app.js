"use strict";
/* Page frame: tabs, the first read of the projects, the user's initials. Each tab has its own module. */
window.Brigade = window.Brigade || {};

const TABS = ["projects", "publisher", "planning", "orchestrator"];
const HOME = "publisher";

function remember(key, value) {
  try {
    localStorage.setItem(key, value);
  } catch (error) {
    /* private mode or blocked storage: the choice just is not remembered */
  }
}

function recall(key) {
  try {
    return localStorage.getItem(key);
  } catch (error) {
    return null;
  }
}

function setNav(collapsed) {
  document.querySelector(".app").classList.toggle("nav-collapsed", collapsed);
  const button = document.getElementById("nav-fold");
  button.setAttribute("aria-expanded", String(!collapsed));
  const label = collapsed ? "Expand the menu" : "Collapse the menu";
  button.setAttribute("aria-label", label);
  button.title = label;
}

function showTab() {
  const wanted = location.hash.slice(1);
  const current = TABS.includes(wanted) ? wanted : HOME;
  for (const name of TABS) {
    document.getElementById(name).hidden = name !== current;
  }
  for (const link of document.querySelectorAll("#tabs a")) {
    link.classList.toggle("active", link.dataset.tab === current);
  }
  if (current === "projects") Brigade.projectsTab.open();
}

async function getJson(url) {
  const response = await fetch(url);
  if (!response.ok) throw new Error(url + " answered HTTP " + response.status);
  return response.json();
}

async function loadProjects() {
  const notice = document.getElementById("notice");
  for (const select of document.querySelectorAll("select.project-select")) Brigade.projects.mount(select);
  Brigade.projects.onChange(() => (notice.hidden = true));
  try {
    const projects = await Brigade.projects.load();
    if (projects.length === 0) {
      if (!location.hash) location.hash = "projects";
      notice.textContent = "No project yet. Add one on the Projects page.";
      notice.hidden = false;
    }
  } catch (error) {
    notice.textContent = "Cannot reach the backend: " + error.message;
    notice.hidden = false;
  }
}

async function start() {
  let health = {};
  try {
    health = await getJson("/api/health");
    document.getElementById("avatar").textContent = health.user_initials;
  } catch (error) {
    /* the project notice reports an unreachable backend */
  }
  await loadProjects(); // the tabs ask for the chosen project, so it is read first
  Brigade.projects.shareSite(health.jira_site_url);
  Brigade.projectsTab.init();
  Brigade.publisher.init({ initials: health.user_initials });
  Brigade.planning.init();
  Brigade.orchestrator.init();
}

window.addEventListener("hashchange", showTab);
setNav(recall("brigade.nav") === "collapsed");
document.getElementById("nav-fold").addEventListener("click", () => {
  const collapsed = !document.querySelector(".app").classList.contains("nav-collapsed");
  setNav(collapsed);
  remember("brigade.nav", collapsed ? "collapsed" : "open");
});

showTab();
start();