/* Starts every feature on each page view. Each feature has its own file;
   to add one, import its function here and call it below. */
import { initBackToTop } from "./back-to-top.min.js";
import { updateCopyrightYear } from "./copyright-year.min.js";
import { initExternalLinks } from "./external-links.min.js";
import { initHomeHero } from "./home-hero.min.js";
import { initLightbox } from "./lightbox.min.js";
import { initNavIcons } from "./nav-icons.min.js";
import { showNewBadges } from "./new-badges.min.js";
import { initProjectFilters } from "./project-filters.min.js";
import { initSeparators } from "./separators.min.js";
import { initThemeMenu } from "./theme-menu.min.js";

// document$ comes from Zensical and fires once the page is ready
document$.subscribe(() => {
  initExternalLinks();
  initLightbox();
  updateCopyrightYear();
  initSeparators();
  initNavIcons();
  initThemeMenu();
  initHomeHero();
  initBackToTop();
  showNewBadges();
  initProjectFilters();
});
