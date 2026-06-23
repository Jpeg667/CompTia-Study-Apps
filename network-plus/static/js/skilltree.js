/* ============================================================
   KNOWLEDGE MAP — Cytoscape.js + dagre renderer
   ------------------------------------------------------------
   Replaces the hand-rolled SVG skill tree. Draws the concept
   prerequisite DAG with a real layered layout (dagre), themed to
   the house palette, coloured by live mastery state, with a lock
   on concepts whose prerequisites aren't solid yet. Clicking a
   node starts a drill scoped to that concept.

   Self-contained: owns #skilltree entirely. It fetches
   /api/skilltree on load and re-renders on every `ccRefresh`
   (the event the app fires after each answer), so colours and
   locks update live.

   Expected /api/skilltree shape (already provided by the backend):
     { nodes: [{ id, label, state, retained, locked }],
       edges: [{ from, to }] }            // 'to' builds on 'from'
   state: 0 untested · 1 shaky · 2 learning · 3 solid
   ============================================================ */
(function () {
  "use strict";

  // Register the dagre layout extension with cytoscape (guarded: some builds
  // auto-register, in which case use() throws — that's fine).
  if (window.cytoscape && window.cytoscapeDagre) {
    try {
      window.cytoscape.use(window.cytoscapeDagre);
    } catch (e) {
      /* already registered */
    }
  }

  // Pull the house colours from the CSS custom properties so the graph always
  // matches the theme (no hardcoded hex). Read fresh each render in case a theme
  // ever changes at runtime.
  function palette() {
    const css = getComputedStyle(document.documentElement);
    const v = (name, fallback) => (css.getPropertyValue(name).trim() || fallback);
    return {
      surface: v("--surface-3", "#1a2536"),
      border: v("--border", "#22314a"),
      text: v("--text", "#e7eef6"),
      faint: v("--text-faint", "#647689"),
      red: v("--red", "#ff5a7a"),
      amber: v("--amber", "#f7b740"),
      green: v("--green", "#52e08a"),
      cyan: v("--cyan", "#2ad8d8"),
    };
  }

  // Border colour for a mastery state (matches the heat map's legend).
  function stateColor(p, state) {
    return { 1: p.red, 2: p.amber, 3: p.green }[state] || p.border;
  }

  // Build the node label: prefix a lock when gated, suffix a ✦ when retained.
  function labelFor(n) {
    return (n.locked ? "🔒 " : "") + n.label + (n.retained ? " ✦" : "");
  }

  // Drop a plain-text fallback if cytoscape is missing or the graph is empty, so
  // the section never renders blank.
  function fallback(mount, data) {
    const byId = {};
    (data && data.nodes ? data.nodes : []).forEach((n) => (byId[n.id] = n.label));
    const needs = {};
    (data && data.edges ? data.edges : []).forEach((e) => {
      (needs[e.to] = needs[e.to] || []).push(byId[e.from] || e.from);
    });
    const lines = (data && data.nodes ? data.nodes : []).map(function (n) {
      const pre = needs[n.id] ? " — needs: " + needs[n.id].join(", ") : "";
      return "• " + n.label + pre;
    });
    mount.innerHTML =
      '<div class="skilltree-fallback">' +
      (lines.length ? lines.join("<br>") : "No concepts to map yet.") +
      "</div>";
  }

  // Scroll the reader to the section that teaches a concept. Falls back to a
  // concept-scoped drill if the API didn't supply a section_id (older payload).
  function gotoConcept(node) {
    const sid = node && node.data ? node.data("sectionId") : null;
    if (sid) {
      const target = document.getElementById(sid);
      if (target) {
        target.scrollIntoView({ behavior: "smooth", block: "start" });
        // Brief highlight so it's obvious we landed.
        target.classList.add("skilltree-jumped");
        setTimeout(() => target.classList.remove("skilltree-jumped"), 1500);
        return;
      }
    }
    // Fallback: scoped drill.
    if (window.htmx) {
      window.htmx.ajax("POST", "/drill/start", {
        target: "#drillStage",
        swap: "innerHTML",
        values: { scope: "concept:" + node.id() },
      });
    }
    const drill = document.getElementById("drill");
    if (drill) drill.scrollIntoView({ behavior: "smooth" });
  }

  async function render() {
    const mount = document.getElementById("skilltree");
    if (!mount) return;

    let data = null;
    try {
      const r = await fetch("/api/skilltree");
      data = r.ok ? await r.json() : null;
    } catch (e) {
      data = null;
    }

    // No cytoscape (vendored lib missing) or no data → text fallback.
    if (!window.cytoscape || !data || !data.nodes || !data.nodes.length) {
      fallback(mount, data);
      return;
    }

    const p = palette();

    // Translate the API payload into cytoscape elements.
    const elements = [];
    data.nodes.forEach(function (n) {
      elements.push({
        data: {
          id: n.id,
          label: labelFor(n),
          state: n.state || 0,
          locked: !!n.locked,
          sectionId: n.section_id || null,
        },
      });
    });
    data.edges.forEach(function (e, i) {
      // 'to' builds on 'from', so the arrow points from prerequisite -> dependent.
      elements.push({ data: { id: "e" + i, source: e.from, target: e.to } });
    });

    // Tear down a previous instance before re-rendering (live recolour path).
    if (mount._cy) {
      try { mount._cy.destroy(); } catch (e) {}
      mount._cy = null;
    }
    mount.innerHTML = "";

    const cy = window.cytoscape({
      container: mount,
      elements: elements,
      // Let the user zoom (wheel + pinch) and pan to explore a dense graph.
      userZoomingEnabled: true,
      userPanningEnabled: true,
      wheelSensitivity: 0.25,
      minZoom: 0.3,
      maxZoom: 3.5,
      boxSelectionEnabled: false,
      autoungrabify: true,
      style: [
        {
          selector: "node",
          style: {
            shape: "round-rectangle",
            "background-color": p.surface,
            "border-width": 1.5,
            "border-color": p.border,
            label: "data(label)",
            color: p.text,
            "font-family": "'JetBrains Mono', monospace",
            "font-size": "12px",
            "text-valign": "center",
            "text-halign": "center",
            "text-wrap": "wrap",
            "text-max-width": "150px",
            width: "label",
            height: "label",
            padding: "12px",
          },
        },
        // Mastery state → border colour (weakest box, matching the heat map).
        { selector: 'node[state = 1]', style: { "border-color": p.red, "border-width": 2 } },
        { selector: 'node[state = 2]', style: { "border-color": p.amber, "border-width": 2 } },
        { selector: 'node[state = 3]', style: { "border-color": p.green, "border-width": 2 } },
        // Locked concepts (a prerequisite isn't solid) read as dimmed.
        { selector: "node[?locked]", style: { opacity: 0.5 } },
        {
          selector: "edge",
          style: {
            width: 1.5,
            "line-color": p.faint,
            "target-arrow-color": p.faint,
            "target-arrow-shape": "triangle",
            "arrow-scale": 0.9,
            "curve-style": "bezier",
          },
        },
        // Hover affordance.
        { selector: "node:active", style: { "overlay-opacity": 0 } },
      ],
      layout: {
        name: "dagre",
        rankDir: "LR",     // prerequisites flow left → right
        nodeSep: 26,
        rankSep: 70,
        fit: true,
        padding: 22,
      },
    });

    cy.fit(undefined, 22);
    if (cy.zoom() > 1.3) { cy.zoom(1.3); cy.center(); }

    // Click a concept → scroll to the section that teaches it.
    cy.on("tap", "node", function (evt) {
      gotoConcept(evt.target);
    });
    // Pointer cursor over nodes.
    cy.on("mouseover", "node", () => (mount.style.cursor = "pointer"));
    cy.on("mouseout", "node", () => (mount.style.cursor = "default"));

    // Overlay: zoom controls + a one-line hint.
    const controls = document.createElement("div");
    controls.className = "skilltree-controls";
    controls.innerHTML =
      '<button type="button" data-act="in"  title="Zoom in">＋</button>' +
      '<button type="button" data-act="out" title="Zoom out">－</button>' +
      '<button type="button" data-act="fit" title="Fit to view">⤢</button>';
    mount.appendChild(controls);
    controls.addEventListener("click", function (e) {
      const b = e.target.closest("button");
      if (!b) return;
      const act = b.dataset.act;
      const center = { x: mount.clientWidth / 2, y: mount.clientHeight / 2 };
      if (act === "in")  cy.zoom({ level: cy.zoom() * 1.25, renderedPosition: center });
      if (act === "out") cy.zoom({ level: cy.zoom() / 1.25, renderedPosition: center });
      if (act === "fit") cy.fit(undefined, 22);
    });

    const hint = document.createElement("div");
    hint.className = "skilltree-hint";
    hint.textContent = "scroll to zoom · drag to pan · click a node to jump to that section";
    mount.appendChild(hint);

    mount._cy = cy;
  }

  // First paint on load, and re-paint whenever an answer fires ccRefresh.
  document.addEventListener("DOMContentLoaded", render);
  document.body.addEventListener("ccRefresh", render);
})();
