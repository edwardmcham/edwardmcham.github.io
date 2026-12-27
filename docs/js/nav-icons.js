/* Adds an icon to each nav tab. Zensical shows tab titles as plain text,
   so icon shortcodes in zensical.toml's nav don't work. */
import { loadIcon } from "./icon-loader.min.js";

// Page path: icon file name in docs/assets/icons
const NAV_ICONS = {
  "/": "home",
  "/resume/": "file-user",
  "/portfolio/": "layout-grid",
  "/blog/": "newspaper",
};

export function initNavIcons() {
  document.querySelectorAll(".md-tabs__link").forEach(async (link) => {
    const name = NAV_ICONS[link.pathname];
    if (!name) return;

    const svg = await loadIcon(name);
    if (link.querySelector(".nav-tab-icon")) return;
    link.insertAdjacentHTML("afterbegin", `<span class="nav-tab-icon">${svg}</span>`);
  });
}
