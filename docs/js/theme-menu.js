/* Closes the theme menu after a choice, a click elsewhere, or Escape.
   Zensical changes the theme itself. */
export function initThemeMenu() {
  const menu = document.querySelector(".emc-theme");
  if (!menu || menu.dataset.ready) return;
  menu.dataset.ready = "true"; // run once, because the header stays in place

  document.addEventListener("click", (event) => {
    if (!event.target.closest(".emc-theme summary")) menu.open = false;
  });
  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape") menu.open = false;
  });
}
