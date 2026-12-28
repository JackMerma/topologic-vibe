/* Tile effects: loader, "drafting" flicker and geometry reveal. */
(() => {
  if (window.__tv) return;
  window.__tv = true;
  const tiles = window.__tvTiles;
  const still = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const pick = (list) => list[Math.floor(Math.random() * list.length)];
  const cell = () => innerWidth / (innerWidth <= 900 ? 12 : 24); // same as --u in style.css
  const layer = (name) => {
    const el = document.createElement("div");
    el.className = name;
    el.setAttribute("aria-hidden", "true");
    document.body.appendChild(el);
    return el;
  };
  const addTile = (parent, x, y, u, cls) => {
    const el = document.createElement("i");
    el.className = cls;
    el.style.cssText = `left:${x}px;top:${y}px;width:${u + 0.5}px;height:${u + 0.5}px`;
    parent.appendChild(el);
    return el;
  };

  /* Loader: covers the slow imports, then breaks into tiles */
  const loader = layer("tv-loader");
  for (const name of ["tv-mark tv-logo", "tv-rule"]) {
    const part = document.createElement("div");
    part.className = name;
    loader.appendChild(part);
  }
  const started = performance.now();
  const ready = () => document.querySelector(".st-key-viz, [data-testid=stException]");
  const openSheet = () => {
    if (!still) {
      const u = cell();
      const cover = layer("tv-cover");
      for (let y = 0; y * u < innerHeight; y++)
        for (let x = 0; x * u < innerWidth; x++) {
          const patterned = Math.random() < 0.16;
          const el = addTile(cover, x * u, y * u, u, patterned ? pick(tiles) : "");
          el.style.animationDelay = `${(x + y) * 22 + Math.random() * 260}ms`;
        }
      setTimeout(() => cover.remove(), 2200);
    }
    loader.remove();
  };
  const wait = setInterval(() => {
    const elapsed = performance.now() - started;
    if ((ready() && elapsed > 1300) || elapsed > 60000) {
      clearInterval(wait);
      openSheet();
    }
  }, 100);
  if (still) return;

  /* Tiles that surface behind the drawing while the agent works */
  const trail = layer("tv-trail");
  const spawn = (col, row) => {
    const u = cell();
    const roll = Math.random();
    const art = roll < 0.4;
    const el = addTile(trail, col * u, row * u, u, art ? pick(tiles) : roll < 0.7 ? "line" : "marks");
    if (art) el.style.rotate = `${pick([0, 90, 180, 270])}deg`;
    el.addEventListener("animationend", () => el.remove());
  };
  setInterval(() => {
    const viz = document.querySelector(".tv-busy") && document.querySelector(".st-key-viz");
    if (!viz || document.hidden) return;
    const u = cell();
    const box = viz.getBoundingClientRect();
    spawn(Math.floor((box.left + Math.random() * box.width) / u), Math.floor((box.top + Math.random() * box.height) / u));
  }, 90);

  /* New geometry is uncovered tile by tile */
  let revision = null;
  const reveal = () => {
    const viz = document.querySelector(".st-key-viz");
    if (!viz) return;
    const u = cell();
    const box = viz.getBoundingClientRect();
    const cover = layer("tv-reveal");
    cover.style.cssText = `left:${box.left}px;top:${box.top}px;width:${box.width}px;height:${box.height}px`;
    const cx = box.width / 2, cy = box.height / 2;
    for (let y = 0; y < box.height; y += u)
      for (let x = 0; x < box.width; x += u) {
        const roll = Math.random();
        const el = addTile(cover, x, y, u, roll < 0.22 ? pick(tiles) : roll < 0.4 ? "solid" : "");
        el.style.animationDelay = `${350 + Math.hypot(x - cx, y - cy) * 0.9 + Math.random() * 220}ms`;
      }
    setTimeout(() => cover.remove(), 2600);
  };
  new MutationObserver(() => {
    const now = document.querySelector(".tv-rev")?.dataset.rev;
    if (now === undefined || now === revision) return;
    const first = revision === null;
    revision = now;
    if (!first) reveal(); // the loader already introduces the first view
  }).observe(document.body, { childList: true, subtree: true, attributes: true, attributeFilter: ["data-rev"] });
})();
