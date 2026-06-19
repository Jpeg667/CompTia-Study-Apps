# Themed Learning

A self-hosted Flask app for building personal interactive study docs in a consistent
dark "Command Center" house style. You feed it study material; it gives you a doc with
spaced-recall section checks, a live mastery dashboard, a real terminal you type into,
clickable diagram questions, a timed exam mode, and a prerequisite knowledge map.

This is the **framework**. Out of the box it boots empty — there is no built-in
content. You author docs by writing rows in `cc/seed.py` using the provided helpers.

## What's in the engine

- **Spaced recall.** Leitner boxes 1–4 with 0/1/3/7-day waits. An anti-inflation rule
  (a same-session repeat can't promote you) keeps the schedule honest.
- **Concept-level mastery**, not per-question. Heat map and TOC dots show the weakest
  Leitner box per concept. Discrete states only — no percentages.
- **Three question types.** Multiple-choice / scenario, terminal-entry (graded
  flag-order-insensitive with cluster decomposition: `tar -xzf` = `tar -zxf`), and
  click-the-diagram hotspots.
- **Misconception engine.** Tag distractors with the broken mental model they reveal;
  hit one and the card names it; aggregate view shows "you've fallen for this ×N";
  one-click drill the questions that expose it.
- **Knowledge Drill.** Spaced-recall session over what's due. Scopes: everything due,
  shaky only (box 1), a single section, a single concept, or a single misconception.
- **Exam simulator.** Timed, no per-question feedback, answers never reach the
  browser. Logs to history (so misses still flow into the mistake log and broken-model
  view), but **does not touch the Leitner schedule** — an exam is assessment, not
  study.
- **Knowledge map.** A Cytoscape.js + dagre graph of concepts and their prerequisites,
  coloured live by mastery, locked nodes dimmed, click to drill.
- **Dashboard.** Review forecast (now / 24h / 7d), daily clear-the-queue ring,
  retention markers (✦ for box-4 survivors), mistake log with recovered badges.

## Run it

```bash
unzip themed-learning.zip && cd themed-learning
python -m venv venv
. venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
python run.py                # http://127.0.0.1:5000
```

First load shows an empty doc with an "Empty framework" hint pointing you at
`cc/seed.py`. The dashboard widgets are present but idle.

## Authoring a doc

Open `cc/seed.py` and write content rows inside `seed_if_empty()`. A worked example
at the bottom of that file shows the exact shape of each helper call — copy it in,
adapt to your material. Three helpers, in rough authoring order:

1. `Concept` rows (the scored ideas — kebab-case ids, stable forever).
2. `Misconception` rows (named broken mental models — optional).
3. `Section` rows (numbered chapters; `body_html` is the teaching content).
4. `db.session.flush()` (so foreign-key targets exist).
5. Questions via `add_mc`, `add_term`, `add_hotspot`.
6. `ConceptEdge` rows (prerequisite edges for the knowledge map).
7. `db.session.commit()`.

Per-doc placeholders to also fill in `templates/`:

- `templates/base.html` — sidebar `brand` and `brand-sub`.
- `templates/doc.html` — hero kicker / title / lede / chips, and the "What You'll
  Learn" bullets. Marked with `{# REPLACE per doc #}` comments.

### Re-seeding during authoring

`seed_if_empty()` only seeds an empty database. To re-seed after editing content,
delete the DB and restart:

```bash
rm instance/cc.sqlite && python run.py
```

### Upgrading without losing progress

Once you have spaced-recall progress you want to keep, **don't** delete the DB. Newer
code that adds columns goes through an idempotent `ALTER TABLE ... ADD COLUMN` check
on startup (`_ensure_schema` in `cc/__init__.py`), so dropping new code over an
existing install preserves your data.

## Architecture

```
themed-learning/
  run.py                # entry point -> cc.create_app()
  cc/
    __init__.py         # app factory + _ensure_schema idempotent migration
    models.py           # SQLAlchemy models
    quiz.py             # Leitner schedule, scoring, terminal grading
    routes.py           # all routes + view helpers
    seed.py             # YOUR CONTENT GOES HERE (currently empty)
  templates/
    base.html, doc.html
    partials/           # question_card, drill, exam, mistakes, misconceptions
  static/
    css/theme.css       # LOCKED house theme — do not edit
    css/app.css         # component additions (use the theme's CSS vars)
    js/app.js           # chrome, charts, panels, exam
    js/skilltree.js     # knowledge-map renderer
    vendor/             # htmx, xterm, apexcharts, confetti, glightbox,
                        # cytoscape, dagre, cytoscape-dagre (all local, no CDN)
    img/                # put diagram assets here for hotspot questions
```

Page is server-rendered; HTMX drives every interaction. Answers POST to the server,
which grades them, updates state, and swaps back a locked card. Each response carries
an `HX-Trigger: ccRefresh` header (plus `ccPromoted` on a real Leitner promotion); the
client repaints all dashboard widgets and fires confetti on a promotion.

## Caveats

- **Single-user by design.** No login, no per-user separation — all progress is
  global. Adding multi-user means adding a `user_id` to `LeitnerRecord`,
  `AnswerEvent`, and an auth layer.
- **`debug=True` in `run.py`.** Fine for local dev (auto-reload, tracebacks), unsafe
  on a network. Turn it off and run behind a real WSGI server (gunicorn/waitress)
  before exposing this to anyone else.
- **No CSRF protection.** Fine for a local single-user tool; add Flask-WTF CSRF if
  this ever takes input from other people.
- Exam option highlighting uses CSS `:has()` (all current browsers). On a very old
  browser the radios still work and submit correctly; only the selected-state
  highlight would be missing.
