/* Home page hero: moving constellation and speed control. */
window.addEventListener("DOMContentLoaded", function() {
  const hero = document.querySelector(".hero-c");
  if (!hero) return; // not the home page

  const sky = hero.querySelector(".hero-c__sky");
  const ctx = sky.getContext("2d");
  const reduce = window.matchMedia("(prefers-reduced-motion: reduce)");
  let speed = reduce.matches ? 0 : 1; // 0, 0.5, 1 or 2
  let width = 0,
    height = 0,
    stars = [],
    timer = 0;

  function resize() {
    const scale = Math.min(window.devicePixelRatio || 1, 2);
    width = sky.clientWidth;
    height = sky.clientHeight;
    sky.width = width * scale;
    sky.height = height * scale;
    ctx.setTransform(scale, 0, 0, scale, 0, 0);
    const count = Math.min(90, Math.round(width * height / 9000));
    stars = Array.from({
      length: count
    }, () => ({
      x: Math.random() * width,
      y: Math.random() * height,
      dx: (Math.random() - .5) * .2,
      dy: (Math.random() - .5) * .2,
      r: .6 + Math.random() * 1.4
    }));
  }

  function draw() {
    ctx.clearRect(0, 0, width, height);
    ctx.strokeStyle = getComputedStyle(hero).getPropertyValue("--line").trim() || "#b8bcc6";
    for (const s of stars) {
      s.x = (s.x + s.dx * speed + width) % width;
      s.y = (s.y + s.dy * speed + height) % height;
    }
    for (let i = 0; i < stars.length; i++) {
      for (let j = i + 1; j < stars.length; j++) {
        const a = stars[i],
          b = stars[j],
          gap = Math.hypot(a.x - b.x, a.y - b.y);
        if (gap > 120) continue;
        ctx.globalAlpha = (1 - gap / 120) * .35; // closer stars, stronger line
        ctx.beginPath();
        ctx.moveTo(a.x, a.y);
        ctx.lineTo(b.x, b.y);
        ctx.stroke();
      }
    }
    ctx.globalAlpha = .6;
    ctx.fillStyle = "#ececec";
    for (const s of stars) {
      ctx.beginPath();
      ctx.arc(s.x, s.y, s.r, 0, 7);
      ctx.fill();
    }
  }

  function loop() {
    draw();
    timer = speed && !document.hidden ? requestAnimationFrame(loop) : 0;
  }

  function restart() {
    cancelAnimationFrame(timer);
    loop();
  }

  function setSpeed(value) {
    speed = value;
    hero.classList.toggle("is-paused", speed === 0);
    if (speed) hero.style.setProperty("--speed", speed);
    hero.querySelectorAll("[data-speed]").forEach(btn =>
      btn.setAttribute("aria-pressed", String(Number(btn.dataset.speed) === speed)));
    restart();
  }

  hero.querySelectorAll("[data-speed]").forEach(btn =>
    btn.addEventListener("click", () => setSpeed(Number(btn.dataset.speed))));
  document.addEventListener("visibilitychange", restart);
  reduce.addEventListener("change", () => setSpeed(reduce.matches ? 0 : 1));
  new ResizeObserver(() => {
    resize();
    restart();
  }).observe(sky);
  new MutationObserver(restart).observe(document.body, {
    attributeFilter: ["data-md-color-primary"]
  });

  setSpeed(speed);
});