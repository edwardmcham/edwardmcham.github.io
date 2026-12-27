/* Opens external links and PDFs in a new tab, and adds an arrow icon to
   external links. Contact icons don't get an arrow. */
import { loadIcon } from "./icon-loader.min.js";

const LINKS = ".md-content a[href]";
const CONTACT_ICONS = ".social-icons, .md-social__link";
const OTHER_SITE_PATH = "/ChessSmackdown/"; // same host, but a separate site

export function initExternalLinks() {
  document.querySelectorAll(LINKS).forEach((link) => {
    if (!link.protocol.startsWith("http")) return; // skip email and phone links

    const isPdf = link.href.endsWith(".pdf");
    const isExternal = link.hostname !== window.location.hostname || link.pathname.startsWith(OTHER_SITE_PATH);

    if (isExternal || isPdf) {
      link.target = "_blank";
      link.rel = "noopener";
    }
    if (isExternal && !link.closest(CONTACT_ICONS)) addArrow(link);
  });
}

async function addArrow(link) {
  const svg = await loadIcon("external-link");
  if (link.querySelector(".external-link-icon")) return;
  link.insertAdjacentHTML("beforeend", `<span class="external-link-icon">${svg}</span>`);
}
