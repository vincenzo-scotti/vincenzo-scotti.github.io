// Navigation, kinetic transitions, publication filters, footer year. No dependencies.
(() => {
  const root = document.documentElement;
  const calm = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* ---- Mobile navigation ------------------------------------------------ */
  const toggle = document.querySelector(".nav-toggle");
  const list = document.getElementById("nav-list");
  const closeNav = () => {
    if (!list) return;
    list.classList.remove("is-open");
    toggle && toggle.setAttribute("aria-expanded", "false");
  };
  if (toggle && list) {
    toggle.addEventListener("click", () => {
      const open = list.classList.toggle("is-open");
      toggle.setAttribute("aria-expanded", String(open));
    });
    document.addEventListener("keydown", (e) => { if (e.key === "Escape") closeNav(); });
  }

  /* ---- Colour mode toggle (black and white / EVA-01) --------------------- */
  const pal = document.querySelector(".palette-toggle");
  if (pal) {
    // The button shows (and names) the version it will switch to
    const sync = () => {
      const label = root.dataset.palette === "eva" ? "Switch to black and white" : "Switch to colour (EVA-01)";
      pal.setAttribute("aria-label", label);
      pal.title = label;
    };
    sync();
    // Pages restored by Back/Forward (or changed in another tab) re-read the saved choice
    const restore = () => {
      let saved = "bw";
      try { saved = localStorage.getItem("palette") || "bw"; } catch (_) {}
      if (saved === "eva") root.dataset.palette = "eva"; else delete root.dataset.palette;
      sync();
    };
    window.addEventListener("pageshow", restore);
    window.addEventListener("storage", (e) => { if (e.key === "palette") restore(); });
    pal.addEventListener("click", () => {
      if (root.dataset.palette === "eva") delete root.dataset.palette; else root.dataset.palette = "eva";
      try { localStorage.setItem("palette", root.dataset.palette || "bw"); } catch (_) {}
      sync();
    });
  }

  /* ---- Kinetic transitions ---------------------------------------------- */
  // Entering: the black speed-line panel (added by the inline head script) sweeps away.
  const panel = document.querySelector(".kinetic-panel");
  if (panel) {
    panel.addEventListener("animationend", (e) => {
      if (e.animationName === "k-in") root.classList.remove("k-in");
    });
  }
  // Coming back through the history cache: never stay covered.
  window.addEventListener("pageshow", (e) => { if (e.persisted) root.classList.remove("k-out", "k-in"); });

  const whoosh = (section) => {
    const head = section && section.querySelector(".section-head");
    if (!head || calm) return;
    head.classList.remove("whoosh");
    void head.offsetWidth; // restart the animation
    head.classList.add("whoosh");
    head.addEventListener("animationend", () => head.classList.remove("whoosh"), { once: true });
  };

  document.addEventListener("click", (e) => {
    const a = e.target.closest("a[href]");
    if (!a || e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || a.target) return;
    const url = new URL(a.href, location.href);
    if (url.protocol !== location.protocol || url.host !== location.host) return; // external link
    if (a.closest("#nav-list")) closeNav();

    const samePage = url.pathname === location.pathname && url.search === location.search;
    if (samePage && url.hash) {
      // In-page jump: let the browser scroll, then streak the heading we land on.
      const target = document.getElementById(decodeURIComponent(url.hash.slice(1)));
      if (target) setTimeout(() => whoosh(target), 350);
      return;
    }
    // Carry the colour choice to the next page in the URL: when local files are opened,
    // Firefox may give each file its own storage, so the next page could not read it.
    url.searchParams.set("palette", root.dataset.palette === "eva" ? "eva" : "bw");
    e.preventDefault();
    if (calm || !panel) { location.href = url.href; return; }
    try { sessionStorage.setItem("kinetic", "1"); } catch (_) {}
    root.classList.remove("k-in");
    root.classList.add("k-out");
    setTimeout(() => { location.href = url.href; }, 430);
  });

  // Arriving on a page with #section in the URL
  if (location.hash) {
    const t = document.getElementById(decodeURIComponent(location.hash.slice(1)));
    if (t) setTimeout(() => whoosh(t), 600);
  }

  /* ---- Speed lines at the screen edges while scrolling ------------------
     Density follows scroll speed; lines fade out when scrolling stops. */
  const canvas = document.querySelector(".scroll-lines");
  if (canvas && !calm) {
    const ctx = canvas.getContext("2d");
    let W = 0, H = 0, dpr = 1, lastY = window.scrollY, energy = 0, running = false, dir = 1;
    const lines = [];
    const resize = () => {
      dpr = Math.min(window.devicePixelRatio || 1, 2);
      W = window.innerWidth; H = window.innerHeight;
      canvas.width = W * dpr; canvas.height = H * dpr;
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    };
    resize();
    window.addEventListener("resize", resize);
    // Width of the free margin on each side (never draw over the content column)
    const strip = () => {
      const wrap = document.querySelector("main .wrap");
      const left = wrap ? wrap.getBoundingClientRect().left : 24;
      return Math.max(14, Math.min(left - 8, 150));
    };
    // Same streaks as the page transition: widths from hairline to chunky,
    // solid at the leading end and fading to nothing at the tail.
    const WIDTHS = [1.5, 2, 2.5, 3, 4, 5, 7, 9];
    const spawn = (n, sw) => {
      for (let i = 0; i < n; i++) {
        const side = Math.random() < 0.5 ? 0 : 1;
        const edge = Math.pow(Math.random(), 1.4) * sw;            // denser near the screen edge
        const len = (80 + Math.random() * 340) * (0.5 + energy);
        const w = WIDTHS[Math.floor(Math.random() * WIDTHS.length)];   // hairline to chunky, like the transition
        lines.push({
          x: side ? W - edge - w : edge, y: Math.random() * (H + len) - len, len, w,
          ink: Math.floor(Math.random() * 6),
          vy: -dir * (14 + Math.random() * 30) * (0.6 + energy),
          life: 1, decay: 0.025 + Math.random() * 0.03,
        });
      }
    };
    const withAlpha = (hex, a) => {
      const h = hex.replace("#", "");
      const n = parseInt(h.length === 3 ? h.replace(/./g, "$&$&") : h, 16);
      return `rgba(${(n >> 16) & 255}, ${(n >> 8) & 255}, ${n & 255}, ${a})`;
    };
    const frame = () => {
      const y = window.scrollY, dy = y - lastY; lastY = y;
      if (dy) dir = Math.sign(dy);
      energy = Math.max(energy * 0.9, Math.min(1, Math.abs(dy) / 45));
      const sw = strip();
      if (energy > 0.04) spawn(Math.max(1, Math.round(energy * 7)), sw);
      ctx.clearRect(0, 0, W, H);
      const css = getComputedStyle(root);
      // colour mode: purple and green lead, orange in between (weights 3 : 2 : 1)
      const inks = root.dataset.palette === "eva"
        ? ["--eva-purple", "--eva-purple", "--eva-purple", "--eva-green", "--eva-green", "--eva-orange"].map((v) => css.getPropertyValue(v).trim())
        : [css.getPropertyValue("--speed").trim() || "#111111"];
      for (let i = lines.length - 1; i >= 0; i--) {
        const l = lines[i];
        l.y += l.vy; l.life -= l.decay;
        if (l.life <= 0) { lines.splice(i, 1); continue; }
        const ink = inks[l.ink % inks.length];
        // head = the end moving forward; it stays solid, the tail fades out
        const up = l.vy < 0;
        const g = ctx.createLinearGradient(0, up ? l.y : l.y + l.len, 0, up ? l.y + l.len : l.y);
        g.addColorStop(0, withAlpha(ink, 1));
        g.addColorStop(0.35, withAlpha(ink, 1));
        g.addColorStop(1, withAlpha(ink, 0));
        ctx.fillStyle = g;
        ctx.globalAlpha = Math.min(1, l.life * 2.5);                // opaque, quick fade only at the end
        ctx.fillRect(l.x, l.y, l.w, l.len);
      }
      ctx.globalAlpha = 1;
      if (lines.length || energy > 0.04) requestAnimationFrame(frame);
      else { running = false; ctx.clearRect(0, 0, W, H); }
    };
    window.addEventListener("scroll", () => {
      if (!running) { running = true; requestAnimationFrame(frame); }
    }, { passive: true });
  }

  /* ---- d20: roll 1–20; a natural 20 turns the die Lichtenstein red ------ */
  const die = document.getElementById("d20");
  const hit = document.querySelector(".d20-hit");
  const burst = document.querySelector(".d20-burst");
  if (die && hit && burst) {
    const num = burst.querySelector(".d20-num");
    const live = document.getElementById("d20-result");
    const rand = () => { const a = new Uint32Array(1); crypto.getRandomValues(a); return a[0] / 4294967296; };
    const roll = () => Math.floor(rand() * 20) + 1;          // fair face, used for the flicker
    // A loaded die that rewards persistence: every roll without a 20 adds 5 points to the
    // chance of a 20 (5%, 10%, 15%, ... 100% by the 20th roll); a 20 resets it.
    // Other results stay uniform over 1–19. The streak survives page changes in this visit.
    let misses = 0;
    try { misses = Number(sessionStorage.getItem("d20-misses")) || 0; } catch (_) {}
    const loadedRoll = () => {
      const p20 = Math.min(1, 0.05 * (misses + 1));
      const r = rand() < p20 ? 20 : Math.floor(rand() * 19) + 1;
      misses = r === 20 ? 0 : misses + 1;
      try { sessionStorage.setItem("d20-misses", String(misses)); } catch (_) {}
      return r;
    };
    let busy = false, hideTimer = 0;
    hit.addEventListener("click", () => {
      if (busy) return;
      busy = true;
      clearTimeout(hideTimer);
      const result = loadedRoll();
      die.classList.remove("crit");
      burst.classList.remove("crit");
      burst.classList.add("show");
      const finish = () => {
        die.classList.remove("rolling");
        burst.classList.remove("rolling");
        const crit = result === 20;
        die.classList.toggle("crit", crit);
        burst.classList.toggle("crit", crit);
        num.textContent = crit ? "NAT\n20!" : String(result);   // two lines: fits the burst
        if (live) live.textContent = crit ? "You rolled a natural 20!" : `You rolled ${result}.`;
        busy = false;
        hideTimer = setTimeout(() => burst.classList.remove("show"), 2600);
      };
      if (calm) return finish();
      die.classList.remove("rolling"); void die.getBBox(); die.classList.add("rolling");
      burst.classList.add("rolling");
      const flicker = setInterval(() => { num.textContent = String(roll()); }, 60);
      setTimeout(() => { clearInterval(flicker); finish(); }, 700);
    });
  }

  /* ---- Hero drawing: click targets (planet spins, coffee steams, shutters swing) */
  document.querySelectorAll(".art-hit").forEach((btn) => {
    btn.addEventListener("click", () => {
      if (calm) return;
      const anim = btn.dataset.anim;
      const targets = btn.dataset.target.split(" ").map((id) => document.getElementById(id)).filter(Boolean);
      targets.forEach((t) => {
        t.classList.remove(anim);
        void t.getBBox();                 // restart if clicked again
        t.classList.add(anim);
      });
      clearTimeout(btn._t);
      btn._t = setTimeout(() => targets.forEach((t) => t.classList.remove(anim)), Number(btn.dataset.ms) || 1500);
    });
  });

  const art = document.querySelector(".hero-art");
  if (art && "IntersectionObserver" in window) {
    new IntersectionObserver(([e]) => art.classList.toggle("offscreen", !e.isIntersecting)).observe(art);
  }

  /* ---- Publication filters: topic x type, topic also from ?topic= -------- */
  const typeChips = document.querySelectorAll(".chip[data-filter]");
  const topicChips = document.querySelectorAll(".chip[data-topic]");
  if (typeChips.length) {
    const state = { type: "all", topic: "all" };
    const apply = () => {
      typeChips.forEach((c) => c.setAttribute("aria-pressed", String(c.dataset.filter === state.type)));
      topicChips.forEach((c) => c.setAttribute("aria-pressed", String(c.dataset.topic === state.topic)));
      let shown = 0;
      document.querySelectorAll(".pub[data-cat]").forEach((li) => {
        const okType = state.type === "all" || li.dataset.cat === state.type;
        const okTopic = state.topic === "all" || (li.dataset.topics || "").split(" ").includes(state.topic);
        li.hidden = !(okType && okTopic);
        if (!li.hidden) shown++;
      });
      document.querySelectorAll(".year-group").forEach((g) => { g.hidden = !g.querySelector(".pub:not([hidden])"); });
      const empty = document.querySelector(".filter-empty");
      if (empty) empty.hidden = shown > 0;
      const url = new URL(location.href);
      if (state.topic === "all") url.searchParams.delete("topic"); else url.searchParams.set("topic", state.topic);
      history.replaceState(null, "", url);
    };
    typeChips.forEach((c) => c.addEventListener("click", () => { state.type = c.dataset.filter; apply(); }));
    topicChips.forEach((c) => c.addEventListener("click", () => { state.topic = c.dataset.topic; apply(); }));
    const wanted = new URLSearchParams(location.search).get("topic");
    if (wanted && [...topicChips].some((c) => c.dataset.topic === wanted)) {
      state.topic = wanted;
      apply();
    }
  }

  const y = document.getElementById("year");
  if (y) y.textContent = new Date().getFullYear();
})();
