/* Filters, sorts and pages the project list on the Portfolio page. */
export function initProjectFilters() {
  const form = document.querySelector(".project-filters");
  if (!form) return; // not the Portfolio page

  const menu = form.closest("details");
  const list = document.querySelector(".project-list");
  const count = document.querySelector(".project-count");
  const pages = document.querySelector(".project-pages");
  const projects = [...list.children]; // newest first, as the blog plugin wrote them
  let page = 1;

  // Fill the Tool and Type lists from the projects
  addOptions(form.elements.tool, projects.flatMap(({ dataset }) => dataset.tools.split("|")));
  addOptions(form.elements.type, projects.map(({ dataset }) => dataset.type));

  function update() {
    const { title, tool, type, sort, size } = Object.fromEntries(new FormData(form));
    const statuses = new FormData(form).getAll("status"); // every checked box

    // Say how many filters are on, because a closed menu hides them
    const on = [title.trim(), tool, type, ...statuses].filter(Boolean).length;
    menu.firstElementChild.textContent = on ? `Filter and sort (${on} on)` : "Filter and sort";

    // 1. Keep the projects that match the filters
    const found = projects.filter(({ dataset }) => {
      return (
        dataset.title.toLowerCase().includes(title.trim().toLowerCase()) &&
        (!tool || dataset.tools.toLowerCase().split("|").includes(tool.toLowerCase())) &&
        (!type || dataset.type === type) &&
        (!statuses.length || statuses.includes(dataset.status))
      );
    });

    // 2. Sort them
    if (sort) found.sort((a, b) => a.dataset[sort].localeCompare(b.dataset[sort]));

    // 3. Show one page of them
    const perPage = Number(size) || found.length || 1; // "All" has no number
    const first = (page - 1) * perPage;
    const shown = found.slice(first, first + perPage);
    list.replaceChildren(...shown);

    count.textContent = shown.length
      ? `Projects found: ${found.length}. Showing ${first + 1}–${first + shown.length}.`
      : "No projects match. Change a filter or select Reset.";
    drawPages(Math.ceil(found.length / perPage));
  }

  function drawPages(total) {
    pages.hidden = total < 2;
    const numbers = Array.from({ length: total }, (_, i) => pageButton(i + 1, i + 1));
    pages.replaceChildren(
      pageButton("« Previous", page - 1, page === 1),
      ...numbers,
      pageButton("Next »", page + 1, page === total),
    );
  }

  function pageButton(label, target, disabled = false) {
    const button = document.createElement("button");
    button.type = "button";
    button.textContent = label;
    button.disabled = disabled;
    if (label === target) button.setAttribute("aria-label", `Page ${label}`);
    if (label === page) button.setAttribute("aria-current", "page");
    button.addEventListener("click", () => {
      page = target;
      update();
      count.focus(); // back to the top of the list, also for keyboard users
    });
    return button;
  }

  function startOver() {
    page = 1;
    update();
  }

  form.addEventListener("input", startOver);
  form.addEventListener("reset", () => setTimeout(startOver)); // wait for the fields to clear
  form.addEventListener("submit", (event) => event.preventDefault()); // Enter must not reload the page

  // Always open beside the list on wide screens, closed at first on others.
  // The second line repeats this when the window changes between the two.
  const wide = matchMedia("(min-width: 76.25em)");
  wide.addEventListener("change", () => (menu.open = wide.matches));
  menu.open = wide.matches;
  menu.hidden = false;
  update();
}

function addOptions(select, values) {
  // One entry per name, whatever its capitals. The oldest project comes last,
  // so its spelling is the one that stays.
  const names = new Map(values.map((value) => [value.toLowerCase(), value]));
  [...names.values()].sort().forEach((name) => select.add(new Option(name)));
}
