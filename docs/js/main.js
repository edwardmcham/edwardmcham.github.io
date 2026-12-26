/* Starts every feature on each page view. Each feature has its own file;
   to add one, import its function here and call it below. */
import { initBackToTop } from "./back-to-top.js";
import { initBlogControls } from "./blog-controls.js";
import { updateCopyrightYear } from "./copyright-year.js";
import { initExternalLinks } from "./external-links.js";
import { initHomeHero } from "./home-hero.js";
import { initLightbox } from "./lightbox.js";
import { initNavIcons } from "./nav-icons.js";
import { initSeparators } from "./separators.js";
import { initThemeMenu } from "./theme-menu.js";

// document$ comes from Zensical and fires once the page is ready
document$.subscribe(() => {
  initExternalLinks();
  initLightbox();
  updateCopyrightYear();
  initSeparators();
  initNavIcons();
  initBlogControls();
  initThemeMenu();
  initHomeHero();
  initBackToTop();
});
