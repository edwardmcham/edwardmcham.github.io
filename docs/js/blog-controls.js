/* Expand all and Collapse all buttons on the Blog page. */
export function initBlogControls() {
  const expand = document.querySelector(".blog-expand-all");
  const collapse = document.querySelector(".blog-collapse-all");
  if (!expand || !collapse) return; // not the Blog page

  expand.addEventListener("click", () => setMonthsOpen(true));
  collapse.addEventListener("click", () => setMonthsOpen(false));
}

function setMonthsOpen(isOpen) {
  document.querySelectorAll(".month-group").forEach((month) => {
    month.open = isOpen;
  });
}
