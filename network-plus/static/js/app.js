/* ============================================================
   Command Center — client glue
   ------------------------------------------------------------
   Owns everything the browser does that HTMX doesn't:
     • page chrome (copy buttons, scroll-spy TOC, mobile nav)
     • terminal-entry questions (mount xterm.js, capture a typed line)
     • the ApexCharts mastery donut + the review calendar
     • repainting the heat map / TOC dots / due-count on every answer
     • a confetti burst when a question is genuinely promoted

   HTMX drives the question flow; this file reacts to the custom events HTMX
   raises from the server's HX-Trigger headers:
     ccRefresh  -> re-pull the chart data and repaint
     ccPromoted -> fire confetti
     ccReset    -> reload the page to a clean slate
   ============================================================ */
(function () {
  "use strict";

  /* ---------- helpers ---------- */
  const $ = (sel, root = document) => root.querySelector(sel);
  const $$ = (sel, root = document) => Array.from(root.querySelectorAll(sel));

  async function getJSON(url) {
    try {
      const r = await fetch(url, { headers: { "X-Requested-With": "fetch" } });
      return r.ok ? await r.json() : null;
    } catch (_) {
      return null; // offline / sandbox: charts just stay as the server-rendered fallback
    }
  }

  /* ============================================================
     PAGE CHROME — copy buttons, scroll-spy, mobile nav
     (Carried over from the house chrome script, unchanged in spirit.)
     ============================================================ */
  function wireCopyButtons(root = document) {
    $$(".term", root).forEach(function (term) {
      const btn = term.querySelector(".copy");
      const pre = term.querySelector("pre");
      if (!btn || !pre || btn.dataset.wired) return;
      btn.dataset.wired = "1";
      btn.addEventListener("click", function () {
        navigator.clipboard.writeText(pre.innerText).then(function () {
          btn.textContent = "copied";
          btn.classList.add("done");
          setTimeout(function () {
            btn.textContent = "copy";
            btn.classList.remove("done");
          }, 1600);
        });
      });
    });
  }

  function wireScrollSpy() {
    const links = $$("nav.toc a");
    const map = {};
    links.forEach((a) => (map[a.getAttribute("href").slice(1)] = a));
    $$("h2[id]").forEach(function (h) {
      new IntersectionObserver(
        function (entries) {
          entries.forEach(function (e) {
            if (e.isIntersecting) {
              links.forEach((l) => l.classList.remove("active"));
              const act = map[e.target.id];
              if (act) act.classList.add("active");
            }
          });
        },
        { rootMargin: "-15% 0px -80% 0px", threshold: 0 }
      ).observe(h);
    });
  }

  function wireMobileNav() {
    const mnav = $("#mnav"),
      toc = $("#toc");
    if (!mnav) return;
    mnav.addEventListener("click", () => toc.classList.toggle("open"));
    toc.addEventListener("click", function (e) {
      if (e.target.tagName === "A") toc.classList.remove("open");
    });
  }

  /* ============================================================
     TERMINAL QUESTIONS — mount xterm.js, run a tiny line editor
     ============================================================ */
  function initTerminals(root = document) {
    if (!window.Terminal) return; // vendored xterm missing; skip gracefully
    const FitAddon = window.FitAddon && window.FitAddon.FitAddon;

    $$(".termq-emu", root).forEach(function (host) {
      if (host.dataset.ready) return; // idempotent: only mount once
      host.dataset.ready = "1";

      const card = host.closest(".qcard");
      const form = card.querySelector(".termq-form");
      const hidden = card.querySelector(".termq-input");
      const prompt = host.dataset.prompt || "you@cc:~$";

      const term = new window.Terminal({
        cursorBlink: true,
        fontSize: 13,
        fontFamily: "'JetBrains Mono', monospace",
        rows: 3,
        theme: {
          background: "#0a0f17",
          foreground: "#d6e6e6",
          cursor: "#2ad8d8",
          selectionBackground: "#22314a",
        },
      });
      let fit = null;
      if (FitAddon) {
        fit = new FitAddon();
        term.loadAddon(fit);
      }
      term.open(host);
      if (fit) {
        try { fit.fit(); } catch (_) {}
      }

      // minimal line editor: echo printable chars, handle Backspace + Enter
      let buffer = "";
      let done = false;
      term.write(prompt + " ");
      term.focus();

      term.onData(function (data) {
        if (done) return;
        if (data === "\r") {
          // Enter: lock input, stash the line, submit the HTMX form
          done = true;
          hidden.value = buffer;
          term.write("\r\n");
          form.requestSubmit(); // dispatches submit -> HTMX posts it
        } else if (data === "\u007f") {
          // Backspace
          if (buffer.length > 0) {
            buffer = buffer.slice(0, -1);
            term.write("\b \b");
          }
        } else if (data >= " " && data <= "~") {
          // printable ASCII
          buffer += data;
          term.write(data);
        }
      });
    });
  }

  /* ============================================================
     CHARTS — mastery donut, heat map, TOC dots, review calendar
     ============================================================ */
  let masteryChart = null;
  const STATE_META = {
    0: { label: "Untested", color: "#1a2536" },
    1: { label: "Shaky", color: "#ff5a7a" },
    2: { label: "Learning", color: "#f7b740" },
    3: { label: "Solid", color: "#52e08a" },
  };

  function paintHeatmap(concepts) {
    const hm = $("#heatmap");
    if (!hm || !concepts) return;
    hm.innerHTML = "";
    concepts.forEach(function (c) {
      const cell = document.createElement("div");
      cell.className =
        "cell" + (c.state ? " st" + c.state : "") + (c.retained ? " retained" : "");
      // retained concepts get a ✦ marker pushed to the right of the label
      cell.innerHTML =
        '<span class="led"></span>' +
        c.label +
        (c.retained ? '<span class="cell-star">✦</span>' : "");
      hm.appendChild(cell);
    });
  }

  function paintMasteryChart(concepts) {
    if (!window.ApexCharts || !concepts) return;
    // Count concepts by state for the donut.
    const counts = [0, 0, 0, 0];
    concepts.forEach((c) => counts[c.state]++);
    const series = [],
      labels = [],
      colors = [];
    [3, 2, 1, 0].forEach(function (st) {
      // order solid -> untested for a nice ring
      if (counts[st] > 0) {
        series.push(counts[st]);
        labels.push(STATE_META[st].label);
        colors.push(STATE_META[st].color);
      }
    });

    const options = {
      chart: { type: "donut", height: 200, fontFamily: "'JetBrains Mono', monospace", foreColor: "#9bacc0" },
      series: series.length ? series : [1],
      labels: labels.length ? labels : ["Untested"],
      colors: colors.length ? colors : ["#1a2536"],
      legend: { position: "bottom", fontSize: "11px", labels: { colors: "#9bacc0" } },
      dataLabels: { enabled: false },
      stroke: { width: 2, colors: ["#0f1620"] },
      plotOptions: {
        pie: {
          donut: {
            size: "62%",
            labels: {
              show: true,
              total: { show: true, label: "concepts", color: "#647689", fontSize: "11px" },
              value: { color: "#2ad8d8", fontFamily: "'Chakra Petch', sans-serif", fontSize: "22px" },
            },
          },
        },
      },
      tooltip: { theme: "dark" },
    };

    if (masteryChart) {
      masteryChart.updateOptions({ series: options.series, labels: options.labels, colors: options.colors });
    } else {
      masteryChart = new window.ApexCharts($("#masteryChart"), options);
      masteryChart.render();
    }
  }

  async function paintDots() {
    const dots = await getJSON("/api/dots");
    if (!dots) return;
    $$("nav.toc a").forEach(function (a) {
      const id = a.getAttribute("href").slice(1);
      const dot = a.querySelector(".tdot");
      if (!dot) return;
      const st = dots[id] || 0;
      dot.className = "tdot" + (st ? " st" + st : "");
    });
  }

  async function paintDue() {
    const data = await getJSON("/api/due-count");
    if (!data) return;
    const el = $("#drillDue"),
      btn = $("#drillBtn");
    if (el)
      el.innerHTML = data.due
        ? "<b>" + data.due + "</b> due for review"
        : "all caught up — nothing due";
    if (btn) btn.disabled = !data.due;
  }

  function paintCalendar(history) {
    const cal = $("#calmap");
    if (!cal || !history) return;
    cal.innerHTML = "";
    // last 16 weeks (112 days), oldest -> newest
    const today = new Date();
    const days = 16 * 7;
    for (let i = days - 1; i >= 0; i--) {
      const d = new Date(today);
      d.setDate(today.getDate() - i);
      const key = d.toISOString().slice(0, 10);
      const n = history[key] || 0;
      // bucket the count into 0-4 intensity levels
      let lvl = 0;
      if (n >= 1) lvl = 1;
      if (n >= 3) lvl = 2;
      if (n >= 6) lvl = 3;
      if (n >= 10) lvl = 4;
      const cell = document.createElement("div");
      cell.className = "day" + (lvl ? " l" + lvl : "");
      cell.title = key + ": " + n + " review" + (n === 1 ? "" : "s");
      cal.appendChild(cell);
    }
  }

  /* ---- stats: daily ring, review forecast, retention count ---- */
  const RING_CIRCUMFERENCE = 163.36; // 2πr for r=26, matches the CSS dasharray

  function paintStats(stats) {
    if (!stats) return;

    // forecast triplet
    const fc = stats.forecast || {};
    setText("#fcNow", fc.due_now);
    setText("#fcDay", fc.next_24h);
    setText("#fcWeek", fc.next_7d);

    // retention headline
    setText("#retCount", (stats.retained || {}).questions);

    // daily ring: lower the dash offset as the percentage climbs
    const ring = stats.ring || { pct: 0 };
    const fg = $("#ringFg");
    const wrap = $(".ring-wrap");
    if (fg) {
      const pct = Math.max(0, Math.min(100, ring.pct || 0));
      fg.style.strokeDashoffset = RING_CIRCUMFERENCE * (1 - pct / 100);
      setText("#ringPct", pct + "%");
      if (wrap) wrap.classList.toggle("full", pct >= 100);
    }
  }

  function setText(sel, val) {
    const el = $(sel);
    if (el && val !== undefined && val !== null) el.textContent = val;
  }

  /* ---- collapsible lazy-loaded review panels (mistake log, broken models) ----
     Each panel is a toggle button + a body div. Opening one fetches its URL into
     its body and closes the other (they share one row). refreshIfOpen() lets the
     live cycle keep an open panel current as you answer. */
  const PANELS = [
    {
      btn: "mistakesToggle", body: "mistakesBody", url: "/mistakes/view",
      open: "Show mistake log", close: "Hide mistake log",
    },
    {
      btn: "miscToggle", body: "misconceptionsBody", url: "/misconceptions/view",
      open: "Show broken mental models", close: "Hide broken mental models",
    },
  ];

  async function fetchInto(url, bodyId) {
    const body = document.getElementById(bodyId);
    if (!body) return;
    body.innerHTML = await fetch(url)
      .then((r) => (r.ok ? r.text() : ""))
      .catch(() => "");
    // swapped-in content can contain HTMX buttons (e.g. 'drill these') — wire them
    if (window.htmx) window.htmx.process(body);
  }

  function closePanel(p) {
    const btn = document.getElementById(p.btn);
    const body = document.getElementById(p.body);
    if (!btn) return;
    btn.classList.remove("open");
    btn.textContent = p.open;
    if (body) body.innerHTML = "";
  }

  function wirePanels() {
    PANELS.forEach(function (p) {
      const btn = document.getElementById(p.btn);
      if (!btn) return;
      btn.addEventListener("click", async function () {
        const opening = !btn.classList.contains("open");
        PANELS.forEach(closePanel); // one open at a time
        if (opening) {
          btn.classList.add("open");
          btn.textContent = p.close;
          await fetchInto(p.url, p.body);
        }
      });
    });
  }

  function refreshOpenPanels() {
    PANELS.forEach(function (p) {
      const btn = document.getElementById(p.btn);
      if (btn && btn.classList.contains("open")) fetchInto(p.url, p.body);
    });
  }

  async function refreshAll() {
    const concepts = await getJSON("/api/heatmap");
    paintHeatmap(concepts);
    paintMasteryChart(concepts);
    paintDots();
    paintDue();
    paintCalendar(await getJSON("/api/history"));
    paintStats(await getJSON("/api/stats"));
    refreshOpenPanels(); // keep an open review panel current as you answer
  }

  /* ============================================================
     CONFETTI — a small burst on a genuine promotion
     ============================================================ */
  function celebrate() {
    if (!window.confetti) return;
    window.confetti({
      particleCount: 70,
      spread: 60,
      origin: { y: 0.7 },
      colors: ["#2ad8d8", "#52e08a", "#b794ff", "#f7b740"],
      disableForReducedMotion: true,
    });
  }

  /* ============================================================
     LIGHTBOX — clickable photos/diagrams
     ============================================================ */
  function initLightbox() {
    if (window.GLightbox && document.querySelector(".glightbox")) {
      window.GLightbox({ selector: ".glightbox" });
    }
  }

  /* ============================================================
     EXAM SIMULATOR — timer, navigator, flagging, guarded submit
     ============================================================ */
  let examTimerId = null;

  function initExam() {
    const form = document.getElementById("examForm");
    if (!form || form.dataset.ready) return; // mount once per shell
    form.dataset.ready = "1";

    const cards = Array.from(form.querySelectorAll(".exam-card"));
    const dotsBox = document.getElementById("examDots");
    const posEl = document.getElementById("examPos");
    const timerEl = document.getElementById("examTimer");
    const total = cards.length;
    const flagged = new Set();
    let cur = 0;

    /* ---- card answered? (a checked radio or a non-empty terminal input) ---- */
    function isAnswered(card) {
      const radio = card.querySelector('input[type="radio"]:checked');
      const term = card.querySelector(".exam-term-input");
      return !!radio || (term && term.value.trim() !== "");
    }

    /* ---- build the navigator dots once ---- */
    cards.forEach(function (card, i) {
      const d = document.createElement("button");
      d.type = "button";
      d.className = "exam-dot";
      d.textContent = i + 1;
      d.addEventListener("click", () => show(i));
      dotsBox.appendChild(d);
    });
    const dots = Array.from(dotsBox.children);

    function paintDots() {
      cards.forEach(function (card, i) {
        const d = dots[i];
        d.classList.toggle("answered", isAnswered(card));
        d.classList.toggle("flagged", flagged.has(i));
        d.classList.toggle("current", i === cur);
      });
    }

    /* ---- show one card ---- */
    function show(i) {
      cur = Math.max(0, Math.min(total - 1, i));
      cards.forEach((c, j) => (c.hidden = j !== cur));
      posEl.textContent = cur + 1;
      const flagBtn = document.getElementById("examFlag");
      flagBtn.classList.toggle("on", flagged.has(cur));
      paintDots();
    }

    document.getElementById("examPrev").addEventListener("click", () => show(cur - 1));
    document.getElementById("examNext").addEventListener("click", () => show(cur + 1));
    document.getElementById("examFlag").addEventListener("click", function () {
      if (flagged.has(cur)) flagged.delete(cur);
      else flagged.add(cur);
      show(cur);
    });

    // repaint dots as answers change
    form.addEventListener("change", paintDots);
    form.addEventListener("input", paintDots);

    // Enter inside a terminal input must NOT submit the whole exam early —
    // treat it as "advance to the next question" instead.
    form.querySelectorAll(".exam-term-input").forEach(function (inp) {
      inp.addEventListener("keydown", function (e) {
        if (e.key === "Enter") {
          e.preventDefault();
          show(cur + 1);
        }
      });
    });

    /* ---- submit (manual or on timeout) ---- */
    function submitExam(skipConfirm) {
      if (!skipConfirm) {
        const unanswered = cards.filter((c) => !isAnswered(c)).length;
        if (unanswered > 0 &&
            !confirm(unanswered + " question(s) still unanswered. Submit anyway?")) {
          return;
        }
      }
      if (examTimerId) {
        clearInterval(examTimerId);
        examTimerId = null;
      }
      form.requestSubmit(); // HTMX posts it; review replaces #examStage
    }
    document.getElementById("examSubmitBtn").addEventListener("click", () => submitExam(false));

    /* ---- countdown ---- */
    let remaining = (parseInt(form.dataset.minutes, 10) || 10) * 60;
    function tick() {
      const m = Math.floor(remaining / 60),
        s = remaining % 60;
      timerEl.textContent = m + ":" + String(s).padStart(2, "0");
      timerEl.classList.toggle("warn", remaining <= 60 && remaining > 20);
      timerEl.classList.toggle("crit", remaining <= 20);
      if (remaining <= 0) {
        submitExam(true); // time's up — auto-submit, no confirm
        return;
      }
      remaining -= 1;
    }
    if (examTimerId) clearInterval(examTimerId);
    tick(); // paint immediately
    examTimerId = setInterval(tick, 1000);

    show(0);
  }

  // "Back to exam setup" on the review screen just clears the stage.
  function wireExamRetake() {
    const btn = document.getElementById("examRetake");
    if (!btn || btn.dataset.ready) return;
    btn.dataset.ready = "1";
    btn.addEventListener("click", function () {
      const stage = document.getElementById("examStage");
      if (stage) stage.innerHTML = "";
    });
  }

  /* ============================================================
     WIRE-UP
     ============================================================ */
  document.addEventListener("DOMContentLoaded", function () {
    wireCopyButtons();
    wireScrollSpy();
    wireMobileNav();
    initTerminals();
    initLightbox();
    wirePanels();
    refreshAll(); // first paint of charts from the APIs
  });

  // After any HTMX swap, (re)wire anything new that came in (e.g. a drill card
  // with a fresh terminal, or copy buttons inside swapped content).
  document.body.addEventListener("htmx:afterSwap", function () {
    initTerminals();
    wireCopyButtons();
    initExam(); // a freshly-swapped exam shell needs its timer/navigator wired
    wireExamRetake(); // the review screen's 'back to setup' button
  });

  // Server-raised events (from HX-Trigger headers).
  document.body.addEventListener("ccRefresh", refreshAll);
  document.body.addEventListener("ccPromoted", celebrate);
  document.body.addEventListener("ccReset", function () {
    window.location.reload();
  });
})();
