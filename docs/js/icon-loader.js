/* Loads an SVG from docs/assets/icons once, then reuses it. */
const ICON_FOLDER = new URL("../assets/icons/", import.meta.url);
const icons = new Map();

export function loadIcon(name) {
  if (!icons.has(name)) {
    icons.set(name, fetch(new URL(`${name}.svg`, ICON_FOLDER)).then((response) => response.text()));
  }
  return icons.get(name);
}
