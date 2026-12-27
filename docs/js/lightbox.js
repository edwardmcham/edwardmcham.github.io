/* Click-to-enlarge pop-up for the certification badge in the footer.
   GLightbox comes from js/glightbox.min.js. */
export function initLightbox() {
  window.GLightbox({
    selector: ".glightbox",
    touchNavigation: true,
    loop: true,
    moreLength: 0,
  });
}
