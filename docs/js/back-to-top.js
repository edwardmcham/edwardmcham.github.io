/* Shows Zensical's Back to top button once the page has scrolled down.
   By default, it appears only when scrolling back up. */
const SHOW_AFTER_SCREENS = 0.5;

export function initBackToTop() {
  const button = document.querySelector('[data-md-component="top"]');
  if (!button) return;

  // The words are hidden, so show them as a tooltip
  button.title = button.textContent.trim();

  const update = () => {
    const isHidden = window.scrollY < window.innerHeight * SHOW_AFTER_SCREENS;
    if (button.hidden !== isHidden) button.hidden = isHidden;
    if (isHidden) button.tabIndex = -1;
    else button.removeAttribute("tabindex");
  };

  // Zensical also hides the button while scrolling down, so undo that
  new MutationObserver(update).observe(button, {
    attributeFilter: ["hidden"]
  });
  window.addEventListener("scroll", update, {
    passive: true
  });
  update();
}
