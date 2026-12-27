/* Wraps each "|" in the page text in a <span>, so css/base.css can add
   space around it. */
const SEPARATOR_CLASS = "job-meta-sep";

export function initSeparators() {
  const root = document.querySelector(".md-content__inner.md-typeset");
  if (!root) return;

  // Collect the text first, because replacing it would upset the walker
  const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
  const textNodes = [];
  while (walker.nextNode()) {
    const node = walker.currentNode;
    const isDone = node.parentElement.closest(`.${SEPARATOR_CLASS}`);
    if (!isDone && node.nodeValue.includes("|")) textNodes.push(node);
  }

  textNodes.forEach((node) => {
    const parts = node.nodeValue.split("|");
    node.replaceWith(...parts.flatMap((part, i) => (i ? [createSeparator(), part] : [part])));
  });
}

function createSeparator() {
  const span = document.createElement("span");
  span.className = SEPARATOR_CLASS;
  span.textContent = "|";
  return span;
}
