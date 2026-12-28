/* Shows the NEW badge on posts and projects from the last 14 days.
   It checks the post date and time on every visit, so badges disappear on time. */
const DAYS = 14;

export function showNewBadges() {
  document.querySelectorAll(".new-badge[data-date]").forEach((badge) => {
    const age = Date.now() - new Date(badge.dataset.date);
    if (age > DAYS * 24 * 60 * 60 * 1000) return;
    badge.hidden = false;
    const project = badge.closest(".project, .card-c");
    if (project) project.dataset.status = "New";
  });
}