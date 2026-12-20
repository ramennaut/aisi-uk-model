// Scrolling steps, the quotes drawer, and the one-screen-at-a-time phone layout.
//
// build.py draws each figure as an SVG whose marks are <g class="mark" data-key=...>, with
// data- attributes describing each mark. Each .step has data-focus, a CSS selector for
// the marks that stay at full strength. A panel's heading and figure pin while the step box
// beside them (under them on a phone) changes from step to step.
//
// The page also carries JSON from build.py. "quotes" maps record id to quote HTML, and
// "drawers-NAME" maps mark key to drawer content. Quote HTML is escaped at build time and
// inserted as is. An open drawer is kept in the URL (#cells=SGP.GOV) so it can be linked.

(function () {
  "use strict";

  const quotes = readJSON("quotes") || {};

  function readJSON(id) {
    const el = document.getElementById(id);
    return el ? JSON.parse(el.textContent) : null;
  }

  // Drawer block types. {html} is inserted as is, {p} becomes a paragraph, {h} a small heading.
  // {q: [ids], first: n, more: "Read the other {n} records"} shows quotes with the rest folded.
  function renderBlocks(blocks) {
    let out = "";
    for (const b of blocks) {
      if (b.html !== undefined) out += b.html;
      else if (b.p !== undefined) out += "<p>" + b.p + "</p>";
      else if (b.h !== undefined) out += "<h4>" + escapeHTML(b.h) + "</h4>";
      else if (b.q) {
        const first = b.first || b.q.length;
        out += b.q.slice(0, first).map((id) => quotes[id]).join("");
        const rest = b.q.slice(first);
        if (rest.length) {
          out += '<details class="more"><summary>' + escapeHTML(b.more.replace("{n}", rest.length)) +
            "</summary>" + rest.map((id) => quotes[id]).join("") + "</details>";
        }
      }
    }
    return out;
  }

  function escapeHTML(s) {
    return String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  }

  // The URL fragment holds either an anchor (#powers) or an open drawer (#lanes=GBR.before).
  function readState() {
    const h = location.hash.slice(1);
    return h.includes("=") ? new URLSearchParams(h) : null;
  }

  function writeState(name, key) {
    const url = location.pathname + location.search;
    history.replaceState(null, "", key ? "#" + new URLSearchParams([[name, key]]).toString() : url);
  }

  // ---------------------------------------------------------------- tooltip
  const tip = document.createElement("div");
  tip.className = "tip";
  tip.hidden = true;
  tip.setAttribute("role", "tooltip");
  document.body.appendChild(tip);

  function showTip(mark, x, y) {
    const rows = JSON.parse(mark.dataset.tip || "[]");
    if (!rows.length) return;
    tip.innerHTML = "<table>" + rows.map(([k, v]) =>
      "<tr><th>" + escapeHTML(k) + "</th><td>" + escapeHTML(v) + "</td></tr>").join("") + "</table>";
    tip.hidden = false;
    const r = tip.getBoundingClientRect();
    const left = Math.min(x + 14, window.innerWidth - r.width - 8);
    const top = y + 14 + r.height > window.innerHeight ? y - r.height - 10 : y + 14;
    tip.style.left = Math.max(8, left) + "px";
    tip.style.top = Math.max(8, top) + "px";
  }

  function hideTip() { tip.hidden = true; }

  // ---------------------------------------------------------------- drawer
  // The drawer opens from a figure mark or an evidence button (<button data-drawer="evidence">).
  // Focus returns to the trigger on close.
  const drawer = document.getElementById("drawer");
  const drawerTitle = document.getElementById("drawer-title");
  const drawerBody = document.getElementById("drawer-body");
  let openFig = null, openTrigger = null, noteShown = false;

  const HL_NOTE = '<p class="hl-note"><mark>Highlighted</mark> words say when a model was tested, ' +
    "or name a developer or model that the record lists. The highlighting is this site's, not the source's.</p>";

  function closeDrawer(restoreFocus) {
    if (!drawer || drawer.hidden) return;
    drawer.hidden = true;
    document.body.classList.remove("drawer-open");
    if (openFig) {
      openFig.classList.remove("has-sel");
      for (const m of openFig.querySelectorAll(".mark.is-sel")) {
        m.classList.remove("is-sel");
        m.setAttribute("aria-pressed", "false");
      }
    }
    if (openTrigger && openTrigger.tagName === "BUTTON") openTrigger.setAttribute("aria-expanded", "false");
    if (restoreFocus && openTrigger) openTrigger.focus({ preventScroll: true });
    openFig = openTrigger = null;
    writeState("", "");
  }

  function openDrawer(o) {
    if (!drawer) return;
    closeDrawer(false);
    openFig = o.fig || null;
    openTrigger = o.trigger;
    if (openFig) {
      openFig.classList.add("has-sel");
      for (const m of openFig.querySelectorAll(".mark")) {
        const on = m.dataset.key === o.trigger.dataset.key;
        m.classList.toggle("is-sel", on);
        if (m.hasAttribute("role")) m.setAttribute("aria-pressed", on ? "true" : "false");
      }
    } else {
      o.trigger.setAttribute("aria-expanded", "true");
    }
    drawerTitle.textContent = o.trigger.dataset.title || "";
    const html = renderBlocks(o.blocks);
    // The highlighting note shows only the first time highlighted quotes appear.
    const note = html.includes("<mark>") && !noteShown;
    if (note) noteShown = true;
    // Phones have no hover, so at 820px wide or less the mark's data-tip rows open at the top of the drawer.
    let facts = "";
    if (window.matchMedia("(max-width: 820px)").matches && o.trigger.dataset.tip) {
      const rows = JSON.parse(o.trigger.dataset.tip);
      if (rows.length) facts = '<table class="drawer-facts">' + rows.map(([k, v]) =>
        "<tr><th>" + escapeHTML(k) + "</th><td>" + escapeHTML(v) + "</td></tr>").join("") + "</table>";
    }
    drawerBody.innerHTML = facts + (note ? HL_NOTE : "") + html;
    drawerBody.scrollTop = 0;
    drawer.hidden = false;
    document.body.classList.add("drawer-open");
    writeState(o.name, o.trigger.dataset.key);
  }

  // Width in px, clamped between 320 and the window width less 24. keep saves it to localStorage.
  function setDrawerWidth(w, keep) {
    const max = window.innerWidth - 24;
    w = Math.max(320, Math.min(max, Math.round(w)));
    drawer.style.setProperty("--drawer-w", w + "px");
    const wide = w >= max - 40;
    const btn = drawer.querySelector(".drawer-size");
    btn.textContent = wide ? "Shrink" : "Expand";
    btn.setAttribute("aria-pressed", wide ? "true" : "false");
    if (keep) try { localStorage.setItem("drawer-w", String(w)); } catch (e) { /* storage off */ }
  }

  if (drawer) {
    let lastW = 460;
    try { lastW = +localStorage.getItem("drawer-w") || 460; } catch (e) { /* storage off */ }
    setDrawerWidth(lastW, false);
    const width = () => drawer.getBoundingClientRect().width;
    drawer.querySelector(".drawer-size").addEventListener("click", () => {
      const max = window.innerWidth - 24;
      if (width() >= max - 40) setDrawerWidth(lastW < max - 40 ? lastW : 460, true);
      else { lastW = width(); setDrawerWidth(max, true); }
    });
    const grip = drawer.querySelector(".drawer-grip");
    grip.addEventListener("pointerdown", (e) => {
      e.preventDefault();
      grip.setPointerCapture(e.pointerId);
      drawer.classList.add("is-dragging");
    });
    grip.addEventListener("pointermove", (e) => {
      if (drawer.classList.contains("is-dragging")) setDrawerWidth(e.clientX, false);
    });
    const stop = () => {
      if (!drawer.classList.contains("is-dragging")) return;
      drawer.classList.remove("is-dragging");
      lastW = width();
      setDrawerWidth(lastW, true);
    };
    grip.addEventListener("pointerup", stop);
    grip.addEventListener("pointercancel", stop);
    grip.addEventListener("keydown", (e) => {
      const d = e.key === "ArrowRight" ? 40 : e.key === "ArrowLeft" ? -40 : 0;
      if (d) { e.preventDefault(); lastW = width() + d; setDrawerWidth(lastW, true); }
    });
    drawer.querySelector(".drawer-close").addEventListener("click", () => closeDrawer(true));
    document.addEventListener("keydown", (e) => { if (e.key === "Escape") closeDrawer(true); });
  }

  // ---------------------------------------------------------------- figures
  const figures = {};
  for (const fig of document.querySelectorAll(".figure[data-chart]")) {
    const name = fig.dataset.chart;
    const drawers = readJSON("drawers-" + name) || {};
    const marks = Array.from(fig.querySelectorAll(".mark"));
    figures[name] = { fig, drawers, marks };

    // Clicking the open mark again closes the drawer.
    function toggle(m) {
      hideTip();
      if (openTrigger === m) { closeDrawer(false); return; }
      if (drawers[m.dataset.key]) openDrawer({ fig, trigger: m, name, blocks: drawers[m.dataset.key] });
    }

    for (const m of marks) {
      m.addEventListener("click", () => toggle(m));
      // SVG elements have no click() method, so the keyboard calls toggle directly.
      m.addEventListener("keydown", (e) => {
        if (e.key === "Enter" || e.key === " ") { e.preventDefault(); toggle(m); }
      });
      m.addEventListener("mousemove", (e) => showTip(m, e.clientX, e.clientY));
      m.addEventListener("mouseleave", hideTip);
      m.addEventListener("focus", () => {
        const r = m.getBoundingClientRect();
        showTip(m, r.right, r.top);
      });
      m.addEventListener("blur", hideTip);
    }
  }

  // ---------------------------------------------------------------- evidence links
  const evidence = readJSON("drawers-evidence") || {};
  const evButtons = Array.from(document.querySelectorAll("button[data-drawer]"));
  for (const btn of evButtons) {
    btn.setAttribute("aria-expanded", "false");
    btn.addEventListener("click", () => {
      if (openTrigger === btn) { closeDrawer(false); return; }
      if (evidence[btn.dataset.key]) openDrawer({ trigger: btn, name: "evidence", blocks: evidence[btn.dataset.key] });
    });
  }

  // Open the drawer named in the URL and scroll its trigger into view.
  const state = readState();
  if (state) {
    for (const [name, key] of state) {
      if (name === "evidence") {
        const btn = evButtons.find((x) => x.dataset.key === key);
        if (btn && evidence[key]) {
          openDrawer({ trigger: btn, name, blocks: evidence[key] });
          btn.scrollIntoView({ block: "center" });
        }
      } else {
        const f = figures[name];
        // The figure has a wide and a narrow drawing. Use the one on screen.
        const m = f && (f.marks.find((x) => x.dataset.key === key && x.getClientRects().length) ||
                        f.marks.find((x) => x.dataset.key === key));
        if (m && f.drawers[key]) {
          openDrawer({ fig: f.fig, trigger: m, name, blocks: f.drawers[key] });
          (f.fig.closest(".scrolly") || f.fig).scrollIntoView({ block: "start" });
        }
      }
      break;
    }
  }

  // --header is the sticky header's height in px. On a phone the header scrolls away, so it is 0.
  const header = document.querySelector(".site-header");
  const sticky = () => !!header && getComputedStyle(header).position === "sticky";
  function setHeader() { document.documentElement.style.setProperty("--header", (sticky() ? header.offsetHeight : 0) + "px"); }
  if (header) { setHeader(); window.addEventListener("resize", setHeader); }

  // ---------------------------------------------------------------- scrolling steps
  // Each .scrolly's scroll stretch is split evenly among its steps. With a .rail the stretch is
  // the .steps column. Without one it is the .runway under the pinned .pin. An empty
  // data-focus leaves every mark at full strength.
  const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)");

  // step is null before a data-enter panel is reached, and then no step is active.
  function activate(scrolly, step, first) {
    const steps = Array.from(scrolly.querySelectorAll(".step"));
    const k = steps.indexOf(step);
    // Ease the box from the old step's height to the new one's.
    const box = scrolly.querySelector(".side .box");
    const h0 = box ? box.offsetHeight : 0;
    steps.forEach((s, i) => { s.classList.toggle("is-active", i === k); s.classList.toggle("is-done", i < k); });
    if (box) box.classList.toggle("at-end", k >= 0 && k === steps.length - 1);
    if (box) {
      box.style.height = "";
      const h1 = box.offsetHeight;
      if (!first && !reduceMotion.matches && h0 && h0 !== h1) {
        box.style.height = h0 + "px";
        void box.offsetHeight;
        box.style.height = h1 + "px";
      }
      place(scrolly, h1);
    }
    // A data-legend step highlights the legend and dims the chart.
    scrolly.classList.toggle("legend-focus", !!step && step.hasAttribute("data-legend"));
    const f = figures[scrolly.dataset.for];
    if (!f || !step) return;
    const sel = step.dataset.focus || "";
    f.fig.classList.toggle("has-focus", !!sel);
    for (const m of f.marks) m.classList.toggle("is-off", !!sel && !m.matches(sel));
    // In a plot with a .cursor, the cursor moves to the step's event and .progress fills up to it.
    // With no event the axis fills to the end and the cursor hides.
    for (const plot of f.fig.querySelectorAll("svg.plot")) {
      const cur = plot.querySelector(".cursor"), bar = plot.querySelector(".progress");
      if (!cur) continue;
      const x0 = +cur.dataset.x0, x1 = +cur.dataset.x1;
      const ev = sel && Array.from(plot.querySelectorAll(".mark[data-cx]")).find((m) => m.matches(sel));
      const x = ev ? +ev.dataset.cx : x1;
      cur.style.transform = "translate(" + (x - x0) + "px, 0)";
      cur.style.opacity = ev ? "1" : "0";
      bar.style.transform = "scaleX(" + (x - x0) / (x1 - x0) + ")";
    }
  }

  const scrollies = Array.from(document.querySelectorAll(".scrolly"));
  const headerHeight = () => (sticky() ? header.offsetHeight : 0);

  const phone = window.matchMedia("(max-width: 820px)");

  // On a phone the step box moves into the pin, under the heading and figure. If the longest
  // step doesn't fit, the plot shrinks by up to a fifth so its text stays legible, then the box
  // overlaps the bottom of the figure. On wider screens a panel taller than the window pins by
  // its bottom edge. GAP is the px left free at the bottom of the screen.
  const GAP = 10;
  function place(sc, boxHeight) {
    const box = sc.querySelector(".side .box");
    if (!box) return;
    if (!sc.room || box.parentNode !== sc.querySelector(".pin")) { box.style.marginTop = ""; return; }
    const over = sc.room.rest + boxHeight - sc.room.room;
    box.style.marginTop = over > 0 ? (GAP - over) + "px" : "";
  }
  function fit() {
    for (const sc of scrollies) {
      const pin = sc.querySelector(".pin");
      const rail = sc.querySelector(".rail");
      const box = sc.querySelector(".side .box");
      pin.style.height = pin.style.top = "";
      pin.style.removeProperty("--lift");
      if (rail) rail.style.height = rail.style.top = "";
      // Turn off transitions while measuring, since an easing margin skews the numbers.
      if (box) { box.style.transition = "none"; box.style.marginTop = ""; box.style.height = ""; }
      sc.room = null;
      const fig = pin.querySelector(".figure");
      const plot = fig && Array.from(fig.querySelectorAll("svg.plot")).find((s) => s.getBoundingClientRect().height > 0);
      if (plot) plot.style.maxHeight = "";
      const onPhone = phone.matches && rail && fig && box;
      if (box && rail) {
        const home = onPhone ? pin : rail;
        if (box.parentNode !== home) home.appendChild(box);
      }
      // On a phone the .evidence element after the .scrolly moves into .side .box, under the last step.
      if (sc.ev === undefined) sc.ev = sc.nextElementSibling && sc.nextElementSibling.matches(".evidence") ? sc.nextElementSibling : null;
      if (sc.ev && box) {
        if (onPhone && sc.ev.parentNode !== box) box.appendChild(sc.ev);
        else if (!onPhone && sc.ev.parentNode === box) sc.after(sc.ev);
      }
      if (onPhone) {
        const top = headerHeight();
        pin.style.top = top + "px";
        const cs = getComputedStyle(box);
        const pad = ["paddingTop", "paddingBottom", "borderTopWidth", "borderBottomWidth"].reduce((a, k) => a + parseFloat(cs[k]), 0);
        const hs = Array.from(box.querySelectorAll(".step")).map((s) => s.offsetHeight);
        if (sc.ev && hs.length) {
          box.classList.add("measure-ev");
          hs[hs.length - 1] += sc.ev.offsetHeight + parseFloat(getComputedStyle(sc.ev).marginTop);
          box.classList.remove("measure-ev");
        }
        const tallest = Math.max(0, ...hs) + pad;
        const room = window.innerHeight - top - GAP;
        const over = pin.offsetHeight - box.offsetHeight + tallest - room;
        if (over > 0 && plot) {
          const h = plot.getBoundingClientRect().height;
          plot.style.maxHeight = Math.max(0.8 * h, h - over) + "px";
        }
        // Half the spare height goes into --lift, above the heading, to center the panel vertically.
        const spare = room - (pin.offsetHeight - box.offsetHeight) - tallest;
        if (spare > 1) pin.style.setProperty("--lift", Math.floor(spare / 2) + "px");
        const rest = pin.offsetHeight - box.offsetHeight;
        sc.room = { rest, room };
        place(sc, box.offsetHeight);
        // Size the pin for the tallest step so the page below stays put between steps.
        const height = Math.min(rest + tallest, room);
        pin.style.height = height + "px";
        const below = top + height;
        rail.style.top = below + "px";
        rail.style.height = Math.max(160, window.innerHeight - below) + "px";
      } else if (pin.scrollHeight > pin.clientHeight + 1) {
        pin.style.height = "auto";
        pin.style.top = (window.innerHeight - pin.offsetHeight) + "px";
      }
      if (box) { void box.offsetHeight; box.style.transition = ""; }
    }
    stories();
  }
  const stickTop = (sc) => parseFloat(getComputedStyle(sc.querySelector(".pin")).top) || headerHeight();

  // ---------------------------------------------------------------- a phone: one screen at a time
  // On a phone the page snaps one screen at a time, with a screen per scrolling step. Text too
  // tall for its screen shrinks with CSS zoom, down to MINZ, and margins are added so no screen
  // shows the edge of the next. PAD is the px kept clear at a screen's edges.
  const root = document.documentElement;
  const MINZ = 0.78, PAD = 16;
  const snaps = document.createElement("div");
  snaps.className = "snaps";
  snaps.setAttribute("aria-hidden", "true");
  let touched = [];
  const docTop = (el) => el.getBoundingClientRect().top + window.scrollY;
  const docBottom = (el) => el.getBoundingClientRect().bottom + window.scrollY;

  // Zooms els down together until measure() is at most room, or zoom reaches MINZ
  function shrink(els, measure, room) {
    let z = 1;
    for (let k = 0; k < 4 && measure() > room + 0.5 && z > MINZ; k++) {
      z = Math.max(MINZ, z * room / measure());
      for (const el of els) { el.style.zoom = z; touched.push(el); }
    }
  }
  // Moves el down until its top is at least y on the page
  function pushTo(el, y) {
    touched.push(el);
    const z = parseFloat(el.style.zoom) || 1;
    const m0 = parseFloat(getComputedStyle(el).marginTop) || 0;
    let extra = 0;
    for (let k = 0; k < 5; k++) {
      const d = y - docTop(el);
      if (d < 0.5 && (k === 0 || d > -0.5)) return;
      extra += d / z;
      el.style.marginTop = (m0 + extra) + "px";
    }
  }
  // Viewport height in px with the browser's toolbars hidden (100lvh)
  function tallScreen() {
    const probe = document.createElement("div");
    probe.style.cssText = "position:absolute;top:0;width:0;height:100vh;height:100lvh;visibility:hidden";
    document.body.appendChild(probe);
    const h = probe.offsetHeight;
    probe.remove();
    return Math.max(h, window.innerHeight);
  }

  // Makes .intro exactly H px tall. The text shrinks first, and the .cover plot gets shorter
  // only if that is not enough.
  function layIntro(H) {
    const intro = document.querySelector(".intro");
    if (!intro) return;
    const cover = intro.querySelector(".figure.cover");
    const plot = cover && Array.from(cover.querySelectorAll("svg.plot")).find((s) => s.getBoundingClientRect().height > 0);
    const texts = Array.from(intro.children).filter((c) => c !== cover);
    touched.push(intro);
    let coverH = 0;
    if (cover) {
      const cs = getComputedStyle(cover);
      coverH = cover.getBoundingClientRect().height + parseFloat(cs.marginTop) + parseFloat(cs.marginBottom);
      cover.style.display = "none";
    }
    shrink(texts, () => intro.offsetHeight, H - coverH);
    if (cover) cover.style.display = "";
    if (plot) {
      touched.push(plot);
      const h = plot.getBoundingClientRect().height;
      plot.style.height = Math.max(60, Math.min(h, H - (intro.offsetHeight - h))) + "px";
    }
    intro.style.height = H + "px";
  }

  // .argument-panel shows one .list at a time, so each list on its own must fit the pinned screen
  function layArgument() {
    const pin = document.querySelector(".argument-panel .pin");
    const lists = pin && pin.querySelector(".lists");
    if (!lists) return;
    const cs = getComputedStyle(pin);
    const room = pin.clientHeight - parseFloat(cs.paddingTop) - parseFloat(cs.paddingBottom);
    lists.classList.add("measure");
    shrink([lists], () => Math.max(...Array.from(lists.children).map((l) => l.getBoundingClientRect().height)), room);
    lists.classList.remove("measure");
  }

  // The method steps fill one pinned screen, so on a short phone they shrink to fit it
  function layMethods() {
    for (const pin of document.querySelectorAll(".methods-panel .pin")) {
      pin.style.height = pin.style.top = "";
      const kids = Array.from(pin.children);
      if (!kids.length) continue;
      const cs = getComputedStyle(pin);
      const room = pin.clientHeight - parseFloat(cs.paddingTop) - parseFloat(cs.paddingBottom);
      shrink(kids, () => kids[kids.length - 1].getBoundingClientRect().bottom - kids[0].getBoundingClientRect().top, room);
    }
  }

  // Lays out .closing, .limits, and .refs as screens and returns their snap points.
  // A unit marked own is centered on its own screen. Other units fill screens in order, and one
  // marked start begins a new screen. LH is tallScreen(). after is the last earlier snap point.
  function layPages(H, LH, after) {
    const units = [];
    const foot = document.querySelector(".site-footer");
    const closing = document.querySelector(".closing");
    if (closing) {
      units.push({ els: [closing.querySelector(":scope > h2"), closing.querySelector(".intro-body > div:first-child")], own: true });
      const means = closing.querySelector(".means");
      if (means) units.push({ els: [means], own: true });
    }
    const limits = document.querySelector(".limits .inner");
    if (limits) units.push({ els: Array.from(limits.children), own: true });
    const refs = document.querySelector(".refs");
    if (refs) {
      const title = refs.querySelector("#refs-title");
      if (title) units.push({ els: [title], start: true });
      for (const li of refs.querySelectorAll("ul > li")) units.push({ els: [li] });
      // Keep the list's note with the last reference
      const note = refs.querySelector(".note");
      if (note && units.length && units[units.length - 1].els[0].matches("li")) units[units.length - 1].els.push(note);
      // The explore row shares the last screen with the footer
      const explore = refs.querySelector(".explore-row");
      if (explore) units.push({ els: [explore], own: true, reserve: foot ? foot.offsetHeight + PAD : 0 });
    }
    if (!units.length) return [];

    const header = headerHeight(), out = [];
    const section = units[0].els[0].closest("section");
    let tPrev = after, prevBottom = section ? docTop(section) : docTop(units[0].els[0]);
    for (let k = 0; k < units.length;) {
      const u = units[k], first = u.els[0];
      let pad = PAD;
      if (u.own) {
        const h = () => docBottom(u.els[u.els.length - 1]) - docTop(first);
        const room = H - (u.reserve || 0);
        shrink(u.els, h, room - 2 * PAD);
        pad = Math.max(PAD, (room - h()) / 2);
      }
      // The unit starts below the previous screen (tPrev + LH) and at least pad below the previous unit
      pushTo(first, Math.max(tPrev + LH + 1, prevBottom + pad));
      const T = docTop(first) - header - pad;
      out.push(T);
      let j = k + 1, last = u.els[u.els.length - 1];
      if (!u.own) {
        while (j < units.length && !units[j].own && !units[j].start) {
          const cand = units[j].els[units[j].els.length - 1];
          if (docBottom(cand) - docTop(first) > H - 2 * PAD) break;
          last = cand;
          j++;
        }
      }
      prevBottom = docBottom(last);
      tPrev = T;
      k = j;
    }
    // The footer goes at the bottom of the last screen if it fits, or centered on its own screen
    if (foot) {
      const fh = foot.offsetHeight;
      if (prevBottom + PAD + fh <= tPrev + H) pushTo(foot, tPrev + H - fh);
      else {
        pushTo(foot, Math.max(tPrev + LH + 1, prevBottom + PAD) + Math.max(PAD, (H - fh) / 2));
        tPrev = docTop(foot) - Math.max(PAD, (H - fh) / 2);
        out.push(tPrev);
      }
    }
    // Pad the page so the last snap point can be reached
    const short = tPrev + H - root.scrollHeight;
    const end = foot || document.body;
    if (short > 0) { touched.push(end); end.style.paddingBottom = (parseFloat(getComputedStyle(end).paddingBottom) + short) + "px"; }
    return out;
  }

  const snapPoints = () => Array.from(snaps.children).map((i) => parseFloat(i.style.top));
  // On a phone an in-page link scrolls to the first screen that shows its target. Scroll snap
  // pulls a plain anchor jump back to the nearest snap point.
  document.addEventListener("click", (e) => {
    if (!root.classList.contains("stories") || e.defaultPrevented) return;
    const a = e.target.closest("a[href]");
    if (!a) return;
    const url = new URL(a.href, location.href);
    const path = (u) => u.pathname.replace(/index\.html$/, "");
    if (!url.hash || path(url) !== path(location) || url.search !== location.search) return;
    const el = document.getElementById(decodeURIComponent(url.hash.slice(1)));
    if (!el) return;
    const y = docTop(el), head = headerHeight(), ys = snapPoints();
    const to = ys.find((s) => y >= s + head - 1 && y < s + window.innerHeight - 40) ?? ys.find((s) => s >= y - head - 2) ?? ys[ys.length - 1];
    e.preventDefault();
    history.pushState(null, "", url.hash);
    window.scrollTo({ top: to, behavior: reduceMotion.matches ? "auto" : "smooth" });
  });

  function stories() {
    for (const el of touched) { el.style.zoom = el.style.marginTop = el.style.height = el.style.paddingBottom = ""; }
    touched = [];
    snaps.textContent = "";
    const on = phone.matches;
    root.classList.toggle("stories", on);
    if (!on) { snaps.remove(); return; }
    if (!snaps.isConnected) document.body.appendChild(snaps);
    const H = root.clientHeight - headerHeight();
    // On a phone the header is not sticky, so its height comes out of the .intro screen
    layIntro(H - (header && !sticky() ? header.offsetHeight : 0));
    layArgument();
    layMethods();
    const ys = [0];
    for (const sc of scrollies) {
      const steps = Array.from(sc.querySelectorAll(".step")), n = steps.length;
      if (!n) continue;
      const t = track(sc);
      // .argument-panel gets one snap point per .list, at the list's last step
      const lists = sc.matches(".argument-panel") ? Array.from(sc.querySelectorAll(".list")) : [];
      const at = lists.length ? lists.map((l) => steps.indexOf(Array.from(l.querySelectorAll(".step")).pop())) : steps.map((s, i) => i);
      for (const i of at) ys.push(t.start + stepRun(t) * (i + 0.5) / n);
    }
    ys.push(...layPages(H, tallScreen(), Math.max(...ys)));
    const max = root.scrollHeight - window.innerHeight;
    for (const y of new Set(ys.map((y) => Math.round(Math.min(max, Math.max(0, y)))))) {
      const mark = document.createElement("i");
      mark.style.top = y + "px";
      snaps.appendChild(mark);
    }
  }

  // Returns a panel's scroll stretch as {start, run} in page px
  function track(sc) {
    const rail = sc.querySelector(".rail");
    if (rail) {
      const steps = sc.querySelector(".steps");
      const top = parseFloat(getComputedStyle(rail).top) || headerHeight();
      return { start: window.scrollY + steps.getBoundingClientRect().top - top,
               run: Math.max(1, steps.offsetHeight - rail.offsetHeight) };
    }
    return { start: window.scrollY + sc.getBoundingClientRect().top - stickTop(sc),
             run: sc.querySelector(".runway").offsetHeight || 1 };
  }

  // --hold (in vh) is the scrolling the panel stays put after its last step. Returns it in px.
  function hold() {
    const v = getComputedStyle(document.documentElement).getPropertyValue("--hold");
    return (parseFloat(v) || 0) / 100 * window.innerHeight;
  }
  const stepRun = (t) => Math.max(1, t.run - hold());

  // Returns -1 (no step) until a data-enter panel is within a quarter screen of its pinned place
  function stepIndex(sc, n) {
    const t = track(sc);
    if (sc.hasAttribute("data-enter") && window.scrollY - t.start < -0.25 * window.innerHeight) return -1;
    const p = (window.scrollY - t.start) / stepRun(t);
    return Math.max(0, Math.min(n - 1, Math.floor(p * n)));
  }

  let ticking = false;
  function update() {
    ticking = false;
    const vh = window.innerHeight;
    for (const sc of scrollies) {
      const box = sc.getBoundingClientRect();
      if (box.bottom < 0 || box.top > vh) continue;
      // A .uk-story panel gets is-in, which fades it in, once it has pinned
      if (sc.closest(".uk-story")) sc.classList.toggle("is-in", box.top - stickTop(sc) < 2);
      const steps = sc.querySelectorAll(".step");
      const i = stepIndex(sc, steps.length);
      const active = i < 0 ? null : steps[i];
      if (steps.length && active !== sc.activeStep) { sc.activeStep = active; activate(sc, active); }
    }
  }

  // On a phone a .scrolly figure's legend is hidden behind a "Show legend" button and opens over the figure.
  // A data-legend step shows the legend.
  for (const legend of document.querySelectorAll(".scrolly .figure > .legend")) {
    const fig = legend.parentNode;
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "legend-toggle";
    btn.setAttribute("aria-expanded", "false");
    btn.textContent = "Show legend";
    legend.before(btn);
    btn.addEventListener("click", () => {
      const open = fig.classList.toggle("show-legend");
      btn.setAttribute("aria-expanded", open);
      btn.textContent = open ? "Hide legend" : "Show legend";
    });
  }

  if (scrollies.length) {
    document.body.classList.add("js-steps");
    for (const sc of scrollies) {
      const steps = sc.querySelectorAll(".step");
      const first = sc.hasAttribute("data-enter") ? null : steps[0];
      if (steps.length) { sc.activeStep = first; activate(sc, first, true); }
    }
    fit();
    if (document.fonts) document.fonts.ready.then(() => { fit(); update(); });
    const onScroll = () => { if (!ticking) { ticking = true; requestAnimationFrame(update); } };
    window.addEventListener("scroll", onScroll, { passive: true });
    window.addEventListener("resize", () => { fit(); onScroll(); });
    update();

    // Arrow keys move between stops, the page positions in px of each step and of the text
    // between panels. Keys typed in a form field or the open drawer are ignored.
    function stops() {
      const out = [0];
      for (const sc of scrollies) {
        const pin = sc.querySelector(".pin");
        if (getComputedStyle(pin).position !== "sticky") continue;
        const n = sc.querySelectorAll(".step").length;
        const t = track(sc);
        // Stop 15% into each step so one press shows one new step
        for (let i = 0; i < n; i++) out.push(Math.round(t.start + (i + 0.15) * stepRun(t) / n));
      }
      // .evidence elements stop 40% down the screen. .closing, .limits, and .refs stop
      // right under the header.
      const top = (el) => el.getBoundingClientRect().top + window.scrollY;
      for (const el of document.querySelectorAll(".evidence")) out.push(Math.round(top(el) - 0.4 * window.innerHeight));
      for (const el of document.querySelectorAll(".closing, .limits, .refs")) out.push(Math.round(top(el) - headerHeight()));
      return out.sort((a, b) => a - b);
    }
    let target = null, targetTimer = 0;
    function goScreen(dir) {
      const ys = snapPoints(), from = target ?? window.scrollY;
      const to = dir > 0 ? ys.find((y) => y > from + 2) : ys.reverse().find((y) => y < from - 2);
      if (to === undefined) return;
      target = to;
      clearTimeout(targetTimer);
      targetTimer = setTimeout(() => { target = null; }, 700);
      window.scrollTo({ top: to, behavior: reduceMotion.matches ? "auto" : "smooth" });
    }
    // On a phone a tap on the left third of the screen goes back a screen, and a tap elsewhere
    // goes forward. Taps on controls, marks, or the drawer, or that end a text selection, are ignored.
    document.addEventListener("click", (e) => {
      if (!root.classList.contains("stories") || e.defaultPrevented || e.button !== 0) return;
      if (drawer && !drawer.hidden) return;
      if (e.target.closest("a, button, input, select, textarea, label, summary, [tabindex], .mark, .site-header, .drawer, .legend")) return;
      const sel = window.getSelection();
      if (sel && !sel.isCollapsed) return;
      goScreen(e.clientX < window.innerWidth / 3 ? -1 : 1);
    });
    document.addEventListener("keydown", (e) => {
      const dir = { ArrowDown: 1, ArrowRight: 1, ArrowUp: -1, ArrowLeft: -1 }[e.key];
      if (!dir || e.altKey || e.ctrlKey || e.metaKey || e.shiftKey) return;
      const el = document.activeElement;
      if (el && (el.closest("input, select, textarea, [contenteditable]") || el.closest("#drawer"))) return;
      if (drawer && !drawer.hidden) return;
      e.preventDefault();
      // On a phone the keys move a screen at a time
      if (root.classList.contains("stories")) { goScreen(dir); return; }
      // During a smooth scroll, count from its target
      const from = target ?? window.scrollY;
      const page = 0.85 * window.innerHeight;
      const max = document.documentElement.scrollHeight - window.innerHeight;
      const all = stops();
      const next = dir > 0 ? all.find((y) => y > from + 2) : all.reverse().find((y) => y < from - 2);
      // Go to the next stop if it is within 2.2 screens, which skips the gap between panels.
      // Otherwise move 85% of a screen.
      const reach = 2.2 * window.innerHeight;
      const near = next !== undefined && Math.abs(next - from) <= reach;
      let to = near ? next : from + dir * page;
      to = Math.max(0, Math.min(max, to));
      target = to;
      clearTimeout(targetTimer);
      targetTimer = setTimeout(() => { target = null; }, 700);
      window.scrollTo({ top: to, behavior: reduceMotion.matches ? "auto" : "smooth" });
    });
  }

  // Each .reveal block fades in as a whole once any of its children scrolls into view.
  const reveals = document.querySelectorAll(".reveal");
  if (reveals.length && "IntersectionObserver" in window) {
    document.body.classList.add("js-reveal");
    const io = new IntersectionObserver((entries) => {
      for (const en of entries) {
        if (!en.isIntersecting) continue;
        const r = en.target.closest(".reveal");
        r.classList.add("is-in");
        r.querySelectorAll(":scope > *").forEach((c) => io.unobserve(c));
      }
    }, { rootMargin: "0px 0px -12% 0px" });
    reveals.forEach((r) => r.querySelectorAll(":scope > *").forEach((c) => io.observe(c)));
  }

  window.addEventListener("scroll", hideTip, { passive: true });
})();
