/* Keeps the footer's copyright year current. */
export function updateCopyrightYear() {
  const year = document.getElementById("copyright-year");
  if (year) year.textContent = new Date().getFullYear();
}
