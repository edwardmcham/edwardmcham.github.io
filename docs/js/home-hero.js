/* Home page hero: moving constellation and speed control. */
const DEFAULT_SPEED = 2; // 0.5, 1 or 2; match aria-pressed in docs/index.md
const MAX_STARS = 90;
const AREA_PER_STAR = 9000; // square pixels
const LINE_LENGTH = 120; // longest line between two stars, in pixels
const STAR_COLOR = "#ececec";

export function initHomeHero() {
  const hero = document.querySelector(".hero-c");
  if (!hero || hero.dataset.ready) return; // not the home page, or already running
  hero.dataset.ready = "true";

  const sky = hero.querySelector(".hero-c__sky");
  const ctx = sky.getContext("2d");
  const speedButtons = hero.querySelectorAll("[data-speed]");
  const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)");

  let speed = DEFAULT_SPEED; // 0, 0.5, 1 or 2
  let width = 0;
  let height = 0;
  let stars = [];
  let frame = 0;

  function resize() {
    const scale = Math.min(window.devicePixelRatio || 1, 2);
    width = sky.clientWidth;
    height = sky.clientHeight;
    sky.width = width * scale;
    sky.height = height * scale;
    ctx.setTransform(scale, 0, 0, scale, 0, 0);

    const count = Math.min(MAX_STARS, Math.round((width * height) / AREA_PER_STAR));
    stars = Array.from({ length: count }, () => createStar(width, height));
  }

  function moveStars() {
    stars.forEach((star) => {
      star.x = (star.x + star.dx * speed + width) % width;
      star.y = (star.y + star.dy * speed + height) % height;
    });
  }

  function drawLines() {
    ctx.strokeStyle = getComputedStyle(hero).getPropertyValue("--hero-line").trim();
    stars.forEach((a, i) => {
      stars.slice(i + 1).forEach((b) => {
        const gap = Math.hypot(a.x - b.x, a.y - b.y);
        if (gap > LINE_LENGTH) return;
        ctx.globalAlpha = (1 - gap / LINE_LENGTH) * 0.35; // closer stars, stronger line
        ctx.beginPath();
        ctx.moveTo(a.x, a.y);
        ctx.lineTo(b.x, b.y);
        ctx.stroke();
      });
    });
  }

  function drawStars() {
    ctx.globalAlpha = 0.6;
    ctx.fillStyle = STAR_COLOR;
    stars.forEach((star) => {
      ctx.beginPath();
      ctx.arc(star.x, star.y, star.radius, 0, 2 * Math.PI);
      ctx.fill();
    });
  }

  function animate() {
    ctx.clearRect(0, 0, width, height);
    moveStars();
    drawLines();
    drawStars();
    frame = speed && !document.hidden ? requestAnimationFrame(animate) : 0;
  }

  function restart() {
    cancelAnimationFrame(frame);
    animate();
  }

  function setSpeed(value) {
    speed = value;
    hero.classList.toggle("is-paused", speed === 0);
    if (speed) hero.style.setProperty("--hero-speed", speed);
    speedButtons.forEach((button) => {
      button.setAttribute("aria-pressed", String(Number(button.dataset.speed) === speed));
    });
    restart();
  }

  speedButtons.forEach((button) => {
    button.addEventListener("click", () => setSpeed(Number(button.dataset.speed)));
  });
  document.addEventListener("visibilitychange", restart);
  reducedMotion.addEventListener("change", () => setSpeed(reducedMotion.matches ? 0 : DEFAULT_SPEED));

  // Redraw when the hero changes size or the theme changes
  new ResizeObserver(() => {
    resize();
    restart();
  }).observe(sky);
  new MutationObserver(restart).observe(document.body, { attributeFilter: ["data-md-color-primary"] });

  setSpeed(reducedMotion.matches ? 0 : DEFAULT_SPEED);
}

function createStar(width, height) {
  return {
    x: Math.random() * width,
    y: Math.random() * height,
    dx: (Math.random() - 0.5) * 0.2,
    dy: (Math.random() - 0.5) * 0.2,
    radius: 0.6 + Math.random() * 1.4,
  };
}
