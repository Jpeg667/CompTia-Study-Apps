"""
Routes.

The page is server-rendered (so the exact Command Center theme is preserved in
Jinja templates), and the interactive bits are driven by HTMX: answering a
question POSTs to the server, which grades it, updates the Leitner state, and
swaps back a 'locked' card. After every answer we fire an `HX-Trigger: ccRefresh`
header; a tiny client listener repaints the ApexCharts heat map, the TOC dots,
the due-count, and the review calendar from the JSON APIs below.

The drill is stateful: its queue of due question-ids lives in the Flask session
so the server can serve one card at a time and tell you when you're done.
"""

import random
from collections import defaultdict
from datetime import datetime, timedelta, timezone

from flask import (
    Blueprint,
    jsonify,
    render_template,
    request,
    session,
)
from markupsafe import escape
from sqlalchemy import func

from .models import (
    AnswerEvent,
    Concept,
    ConceptEdge,
    LeitnerRecord,
    Misconception,
    Option,
    Question,
    Section,
    db,
    utcnow,
)
from .quiz import (
    grade_terminal,
    is_due,
    next_due,
    record_answer,
    state_for,
)

bp = Blueprint("cc", __name__)

KEYS = ["A", "B", "C", "D", "E"]


# ----------------------------------------------------------------------------
# View helpers — turn ORM rows into the small dicts the templates expect.
# ----------------------------------------------------------------------------

def _question_view(q: Question, shuffle: bool = True) -> dict:
    """Build the render context for one question card.

    Options are shuffled here (server-side) so answer positions can't be
    memorised, then frozen into the returned dict — the same order is reused
    when the locked card is rendered back, so feedback lines up with choices.
    """
    opts = list(q.options)
    if shuffle:
        random.shuffle(opts)
    view_opts = [
        {
            "id": o.id,
            "key": KEYS[i] if i < len(KEYS) else str(i + 1),
            "text_html": o.text_html,
            "is_correct": o.is_correct,
            "feedback_html": o.feedback_html,
            # hotspot clickable region (None for non-hotspot options)
            "region": (
                {"x": o.region_x, "y": o.region_y, "w": o.region_w, "h": o.region_h}
                if o.region_x is not None else None
            ),
        }
        for i, o in enumerate(opts)
    ]
    return {
        "id": q.id,
        "qtype": q.qtype,
        "concept_label": q.concept.label,
        "prompt_html": q.prompt_html,
        "explanation_html": q.explanation_html,
        "expected_cmd": q.expected_cmd,
        "term_prompt": q.term_prompt or "you@cc:~$",
        "image_path": q.image_path,
        "options": view_opts,
    }


def _concept_states() -> list[dict]:
    """Weakest-box state per concept, for the heat map. Ordered by label.

    Also flags `retained`: every question for the concept has climbed to box 4,
    meaning each survived the full 1→3→7 ladder across real elapsed time — not
    just recognised once. That's the honest definition of 'retained'.
    """
    # Pull every Leitner box keyed by concept in one pass.
    rows = (
        db.session.query(Question.concept_id, LeitnerRecord.box)
        .join(LeitnerRecord, LeitnerRecord.question_id == Question.id)
        .all()
    )
    by_concept: dict[str, list[int]] = defaultdict(list)
    for concept_id, box in rows:
        by_concept[concept_id].append(box)

    # How many questions each concept has total — a concept is only 'retained'
    # if ALL of its questions are answered and sitting in box 4.
    totals = dict(
        db.session.query(Question.concept_id, func.count())
        .group_by(Question.concept_id)
        .all()
    )

    out = []
    for c in db.session.execute(db.select(Concept).order_by(Concept.label)).scalars():
        boxes = by_concept.get(c.id, [])
        retained = (
            bool(boxes)
            and len(boxes) == totals.get(c.id, 0)
            and min(boxes) == 4
        )
        out.append(
            {
                "id": c.id,
                "label": c.label,
                "state": state_for(boxes),
                "retained": retained,
            }
        )
    return out


def _section_states() -> dict[str, int]:
    """Weakest-box state per section, for the TOC mastery dots."""
    rows = (
        db.session.query(Question.section_id, LeitnerRecord.box)
        .join(LeitnerRecord, LeitnerRecord.question_id == Question.id)
        .all()
    )
    by_sec: dict[str, list[int]] = defaultdict(list)
    for section_id, box in rows:
        by_sec[section_id].append(box)
    return {sec: state_for(boxes) for sec, boxes in by_sec.items()}


def _due_questions() -> list[Question]:
    """Every question whose Leitner record says it's due (or that's never been
    answered). Returned in stable id order; the drill shuffles its own copy."""
    questions = db.session.execute(
        db.select(Question).order_by(Question.id)
    ).scalars().all()
    recs = {r.question_id: r for r in db.session.execute(db.select(LeitnerRecord)).scalars()}
    return [q for q in questions if is_due(recs.get(q.id))]


# ----------------------------------------------------------------------------
# Page
# ----------------------------------------------------------------------------

@bp.route("/")
def index():
    sections = db.session.execute(
        db.select(Section).order_by(Section.order_index)
    ).scalars().all()

    # Attach a shuffled question view-list to each section for the inline checks.
    section_views = []
    for s in sections:
        section_views.append(
            {
                "id": s.id,
                "num": s.num,
                "title": s.title,
                "tagline": s.tagline,
                "body_html": s.body_html,
                "questions": [_question_view(q) for q in s.questions],
            }
        )

    return render_template(
        "doc.html",
        sections=section_views,
        concepts=_concept_states(),
        section_states=_section_states(),
        due_count=len(_due_questions()),
    )


# ----------------------------------------------------------------------------
# Inline section-check answering (mc / scn / term)
# ----------------------------------------------------------------------------

def _misc_view(option) -> dict | None:
    """The misconception a (wrong) option reveals, as a small dict for the
    template — or None if the option carries no tag."""
    if option is None or not option.misconception_id:
        return None
    m = db.session.get(Misconception, option.misconception_id)
    if m is None:
        return None
    return {"id": m.id, "label": m.label, "blurb": m.blurb}


def _answer_and_render(q: Question, correct: bool, chosen_id, typed, misconception=None):
    """Shared tail for every answer endpoint: record the result, then render the
    locked card. The ccRefresh trigger tells the client to repaint the charts."""
    result = record_answer(
        q.id, correct, chosen_option_id=chosen_id, typed_cmd=typed
    )
    # Locked render uses a stable order (correctness is keyed by option id, so
    # the highlighting is right either way; not reshuffling just stops the
    # letters from jumping around between the interactive and locked states).
    qv = _question_view(q, shuffle=False)
    html = render_template(
        "partials/question_card.html",
        q=qv,
        locked=True,
        correct=correct,
        chosen_id=chosen_id,
        typed=typed,
        in_drill=False,
        misconception=misconception,
    )
    # Fire confetti only on a genuine promotion (not a same-session victory lap).
    triggers = "ccRefresh, ccPromoted" if result["promoted"] else "ccRefresh"
    return (html, 200, {"HX-Trigger": triggers})


@bp.route("/answer/<qid>", methods=["POST"])
def answer(qid):
    """Grade an mc/scn question. Body: option_id."""
    q = db.session.get(Question, qid)
    if q is None:
        return ("Unknown question", 404)
    option_id = request.form.get("option_id", type=int)
    chosen = next((o for o in q.options if o.id == option_id), None)
    correct = bool(chosen and chosen.is_correct)
    misc = None if correct else _misc_view(chosen)
    return _answer_and_render(q, correct, chosen_id=option_id, typed=None, misconception=misc)


@bp.route("/answer-term/<qid>", methods=["POST"])
def answer_term(qid):
    """Grade a terminal question. Body: typed (the command the user entered)."""
    q = db.session.get(Question, qid)
    if q is None or q.qtype != "term":
        return ("Unknown question", 404)
    typed = request.form.get("typed", "")
    correct = grade_terminal(typed, q.expected_cmd or "")
    return _answer_and_render(q, correct, chosen_id=None, typed=typed)


# ----------------------------------------------------------------------------
# Knowledge Drill — stateful, one card at a time, queue held in the session
# ----------------------------------------------------------------------------

def _all_questions() -> list[Question]:
    return db.session.execute(
        db.select(Question).order_by(Question.id)
    ).scalars().all()


def _scoped_questions(scope: str) -> list[Question]:
    """Pick the question set for a drill based on a scope string:

        "due"   (default) - everything currently due (the honest spaced set)
        "shaky"           - every question sitting in box 1, due or not (cram
                            your weak spots)
        "s1"/"s2"/...     - every question in that section, due or not (review
                            one area on demand)

    Scopes other than "due" intentionally ignore the due schedule so you can
    cram — and that's safe, because the anti-inflation rule means answering a
    not-yet-due question correctly records nothing, so cramming can't fast-track
    the schedule. It only logs the practice.
    """
    if scope == "shaky":
        recs = {
            r.question_id: r
            for r in db.session.execute(db.select(LeitnerRecord)).scalars()
        }
        return [q for q in _all_questions() if recs.get(q.id) and recs[q.id].box == 1]

    if scope.startswith("misc:"):
        # Drill the questions that can expose a given misconception — i.e. any
        # question with a distractor tagged with it. Targets a broken model.
        mid = scope.split(":", 1)[1]
        qids = set(
            db.session.execute(
                db.select(Option.question_id).where(Option.misconception_id == mid)
            ).scalars()
        )
        return [q for q in _all_questions() if q.id in qids]

    if scope.startswith("concept:"):
        cid = scope.split(":", 1)[1]
        return db.session.execute(
            db.select(Question).filter_by(concept_id=cid).order_by(Question.id)
        ).scalars().all()

    section_ids = set(db.session.execute(db.select(Section.id)).scalars())
    if scope in section_ids:
        return db.session.execute(
            db.select(Question).filter_by(section_id=scope).order_by(Question.id)
        ).scalars().all()

    return _due_questions()


@bp.route("/drill/start", methods=["POST"])
def drill_start():
    scope = request.form.get("scope", "due")
    queue = [q.id for q in _scoped_questions(scope)]
    random.shuffle(queue)
    session["drill"] = {"queue": queue, "idx": 0, "right": 0, "total": len(queue)}
    if not queue:
        return render_template("partials/drill_summary.html", right=0, missed=0, total=0)
    return _serve_drill_card()


@bp.route("/drill/answer/<qid>", methods=["POST"])
def drill_answer(qid):
    """Grade the current drill card, then return the locked card with a Next/Finish
    button that pulls the following card."""
    state = session.get("drill")
    q = db.session.get(Question, qid)
    if not state or q is None:
        return ("Drill expired", 409)

    if q.qtype == "term":
        typed = request.form.get("typed", "")
        correct = grade_terminal(typed, q.expected_cmd or "")
        chosen_id = None
        misc = None
    else:
        option_id = request.form.get("option_id", type=int)
        chosen = next((o for o in q.options if o.id == option_id), None)
        correct = bool(chosen and chosen.is_correct)
        chosen_id, typed = option_id, None
        misc = None if correct else _misc_view(chosen)

    record_answer(q.id, correct, chosen_option_id=chosen_id, typed_cmd=typed)
    if correct:
        state["right"] += 1
        session["drill"] = state

    last = state["idx"] + 1 >= state["total"]
    qv = _question_view(q, shuffle=False)  # stable order on the locked card
    html = render_template(
        "partials/question_card.html",
        q=qv,
        locked=True,
        correct=correct,
        chosen_id=chosen_id,
        typed=typed,
        in_drill=True,
        last=last,
        misconception=misc,
    )
    triggers = "ccRefresh, ccPromoted" if correct else "ccRefresh"
    return (html, 200, {"HX-Trigger": triggers})


@bp.route("/drill/advance", methods=["POST"])
def drill_advance():
    state = session.get("drill")
    if not state:
        return ("Drill expired", 409)
    state["idx"] += 1
    session["drill"] = state
    if state["idx"] >= state["total"]:
        missed = state["total"] - state["right"]
        return render_template(
            "partials/drill_summary.html",
            right=state["right"],
            missed=missed,
            total=state["total"],
        )
    return _serve_drill_card()


def _serve_drill_card():
    """Render the question at the current queue index, wrapped with the drill
    meta line ('question N / M · concept')."""
    state = session["drill"]
    qid = state["queue"][state["idx"]]
    q = db.session.get(Question, qid)
    qv = _question_view(q, shuffle=True)
    return render_template(
        "partials/drill_card.html",
        q=qv,
        idx=state["idx"] + 1,
        total=state["total"],
    )


# ----------------------------------------------------------------------------
# Exam simulator — timed, no per-question feedback, score + review at the end
# ----------------------------------------------------------------------------
# Deliberate design choices:
#   • The exam does NOT alter Leitner state. It's an assessment, not a study
#     session; demoting everything you fumble under time pressure would wreck the
#     spaced-recall schedule. Answers are still logged to AnswerEvent so the
#     mistake log, misconception tally, and review calendar pick them up.
#   • Correct answers/feedback are never sent to the browser. Cards render answer-
#     free; grading happens here on submit.

def _exam_question_view(q: Question) -> dict:
    """Like _question_view, but stripped of everything that would reveal the
    answer (no is_correct, no feedback). Safe to render into the exam page."""
    opts = list(q.options)
    random.shuffle(opts)
    return {
        "id": q.id,
        "qtype": q.qtype,
        "concept_label": q.concept.label,
        "prompt_html": q.prompt_html,
        "term_prompt": q.term_prompt or "you@cc:~$",
        "image_path": q.image_path,
        "options": [
            {"id": o.id, "key": KEYS[i] if i < len(KEYS) else str(i + 1),
             "text_html": o.text_html,
             "region": (
                 {"x": o.region_x, "y": o.region_y, "w": o.region_w, "h": o.region_h}
                 if o.region_x is not None else None
             )}
            for i, o in enumerate(opts)
        ],
    }


@bp.route("/exam/start", methods=["POST"])
def exam_start():
    """Begin an exam: sample N questions from the whole bank, stash the spec in
    the session, and render the answer-free exam shell."""
    raw_count = request.form.get("count", "10")
    minutes = request.form.get("minutes", type=int) or 10

    all_qs = _all_questions()
    if not all_qs:
        return render_template("partials/exam_review.html", review=[], correct=0,
                               total=0, pct=0, elapsed="0:00")
    if raw_count == "all":
        count = len(all_qs)
    else:
        try:
            count = int(raw_count)
        except (TypeError, ValueError):
            count = 10
    count = max(1, min(count, len(all_qs)))

    chosen = random.sample(all_qs, count)
    session["exam"] = {
        "qids": [q.id for q in chosen],
        "minutes": minutes,
        "started": utcnow().isoformat(),
    }
    return render_template(
        "partials/exam_shell.html",
        questions=[_exam_question_view(q) for q in chosen],
        minutes=minutes,
    )


@bp.route("/exam/submit", methods=["POST"])
def exam_submit():
    """Grade the whole exam server-side, log the answers (without touching the
    spaced-recall schedule), and render the score + full review."""
    spec = session.get("exam")
    if not spec:
        return ("Exam expired", 409)

    review, correct_count = [], 0
    for qid in spec["qids"]:
        q = db.session.get(Question, qid)
        if q is None:
            continue

        if q.qtype == "term":
            typed = request.form.get(f"term_{qid}", "").strip()
            correct = grade_terminal(typed, q.expected_cmd or "") if typed else False
            chosen_id, typed_cmd = None, typed
            your_html = "<code>" + (str(escape(typed)) or "(blank)") + "</code>"
            correct_html = "<code>" + str(escape(q.expected_cmd or "")) + "</code>"
            misc = None
        else:
            oid = request.form.get(f"ans_{qid}", type=int)
            chosen = next((o for o in q.options if o.id == oid), None)
            correct = bool(chosen and chosen.is_correct)
            chosen_id, typed_cmd = oid, None
            your_html = chosen.text_html if chosen else "<em>(no answer)</em>"
            correct_opt = next((o for o in q.options if o.is_correct), None)
            correct_html = correct_opt.text_html if correct_opt else ""
            misc = None if correct else _misc_view(chosen)

        if correct:
            correct_count += 1

        # Log the answer (history/mistakes/misconceptions) but NOT via
        # record_answer — the exam must not move Leitner boxes.
        db.session.add(
            AnswerEvent(
                question_id=qid, correct=correct,
                chosen_option_id=chosen_id, typed_cmd=typed_cmd,
            )
        )
        review.append(
            {
                "concept_label": q.concept.label,
                "prompt_html": q.prompt_html,
                "correct": correct,
                "your_html": your_html,
                "correct_html": correct_html,
                "explanation_html": q.explanation_html,
                "misconception": misc,
            }
        )
    db.session.commit()

    total = len(review)
    pct = round(100 * correct_count / total) if total else 0

    # Elapsed time, formatted m:ss.
    try:
        started = datetime.fromisoformat(spec["started"])
        secs = max(0, int((utcnow() - started).total_seconds()))
    except (ValueError, KeyError):
        secs = 0
    elapsed = f"{secs // 60}:{secs % 60:02d}"

    session.pop("exam", None)
    # New AnswerEvents → refresh the calendar/mistake/misconception views.
    return (
        render_template(
            "partials/exam_review.html",
            review=review, correct=correct_count, total=total, pct=pct, elapsed=elapsed,
        ),
        200,
        {"HX-Trigger": "ccRefresh"},
    )




@bp.route("/api/skilltree")
def api_skilltree():
    """Nodes (concepts with live mastery) + prerequisite edges for the knowledge
    map. `locked` = at least one prerequisite isn't solid yet (state < 3).
    Each node also carries `section_id` so a click on the map can scroll the
    reader to the section that teaches that concept."""
    states = {c["id"]: c for c in _concept_states()}
    edges = [
        {"from": e.prereq_id, "to": e.concept_id}
        for e in db.session.execute(db.select(ConceptEdge)).scalars()
    ]
    prereqs = defaultdict(list)
    for e in edges:
        prereqs[e["to"]].append(e["from"])

    # Map each concept to the earliest section that exercises it (the section
    # that teaches it). A concept may appear in multiple sections; lowest order
    # wins. Umbrella concepts with no direct questions inherit the section of
    # any concept that builds on them (BFS over prereq edges).
    section_for: dict[str, tuple[str, int]] = {}
    rows = (
        db.session.query(Question.concept_id, Question.section_id, Section.order_index)
        .join(Section, Section.id == Question.section_id)
        .all()
    )
    for cid, sid, order in rows:
        cur = section_for.get(cid)
        if cur is None or order < cur[1]:
            section_for[cid] = (sid, order)

    dependents: dict[str, list[str]] = defaultdict(list)
    for e in edges:
        dependents[e["from"]].append(e["to"])

    from collections import deque

    def resolve(cid: str) -> tuple[str, int] | None:
        """BFS over the prereq graph (both directions). The first neighbor that
        has a section wins, so closest-topic neighbors are preferred over
        distant ones reached through a long chain."""
        seen: set[str] = {cid}
        q: deque[str] = deque([cid])
        while q:
            cur = q.popleft()
            if cur != cid and cur in section_for:
                return section_for[cur]
            for nb in dependents.get(cur, []) + prereqs.get(cur, []):
                if nb not in seen:
                    seen.add(nb)
                    q.append(nb)
        return None

    for cid in list(states.keys()):
        if cid not in section_for:
            r = resolve(cid)
            if r is not None:
                section_for[cid] = r

    nodes = [
        {
            **c,
            "locked": any(states.get(p, {}).get("state", 0) < 3 for p in prereqs[cid]),
            "section_id": section_for.get(cid, (None,))[0],
        }
        for cid, c in states.items()
    ]
    return jsonify({"nodes": nodes, "edges": edges})


@bp.route("/api/heatmap")
def api_heatmap():
    return jsonify(_concept_states())


@bp.route("/api/dots")
def api_dots():
    return jsonify(_section_states())


@bp.route("/api/due-count")
def api_due_count():
    return jsonify({"due": len(_due_questions())})


@bp.route("/api/history")
def api_history():
    """Reviews per day (UTC), for the cal-heatmap calendar. Returns
    { 'YYYY-MM-DD': count } for every day that had at least one answer."""
    rows = (
        db.session.query(
            func.date(AnswerEvent.ts).label("d"), func.count().label("n")
        )
        .group_by("d")
        .all()
    )
    return jsonify({str(d): n for d, n in rows})


@bp.route("/api/stats")
def api_stats():
    """Everything the dashboard widgets need in one round-trip:

      forecast  - how many reviews are due now / in the next 24h / next 7 days
      ring      - today's 'clear your due queue' progress (fills, caps at 100%)
      retained  - counts of questions/concepts that reached box 4
    """
    now = utcnow()
    recs = {
        r.question_id: r
        for r in db.session.execute(db.select(LeitnerRecord)).scalars()
    }
    questions = _all_questions()

    # --- forecast: bucket each question by when it next comes due ---
    # 'Due now' uses is_due() (the same authority the rest of the app uses) so an
    # untested/overdue question is always counted here — never lost to a few
    # microseconds of clock drift between `now` and next_due()'s own utcnow().
    due_now = next_24h = next_7d = 0
    for q in questions:
        rec = recs.get(q.id)
        if is_due(rec):
            due_now += 1
            continue
        delta = next_due(rec) - now
        if delta <= timedelta(days=1):
            next_24h += 1
        if delta <= timedelta(days=7):
            next_7d += 1  # cumulative upcoming-within-a-week (includes +24h)

    # --- daily ring: cleared today / (cleared today + still due) ---
    # 'Cleared' = a question answered today that is no longer due (you reviewed
    # it and it's now waiting out its interval). Distinct per question, so you
    # can't inflate the ring by hammering the same card.
    start_today = datetime(now.year, now.month, now.day)  # naive UTC midnight
    answered_today = set(
        db.session.execute(
            db.select(AnswerEvent.question_id).where(AnswerEvent.ts >= start_today)
        ).scalars()
    )
    cleared = sum(1 for qid in answered_today if not is_due(recs.get(qid)))
    goal = cleared + due_now
    ring_pct = round(100 * cleared / goal) if goal else 100

    # --- retention: survived the full 1→3→7 ladder into box 4 ---
    retained_questions = sum(1 for r in recs.values() if r.box == 4)
    retained_concepts = sum(1 for c in _concept_states() if c["retained"])

    return jsonify(
        {
            "forecast": {"due_now": due_now, "next_24h": next_24h, "next_7d": next_7d},
            "ring": {"cleared": cleared, "goal": goal, "pct": ring_pct},
            "retained": {"questions": retained_questions, "concepts": retained_concepts},
        }
    )


@bp.route("/mistakes/view")
def mistakes_view():
    """Render the mistake log: every question you've ever missed, newest first,
    with what you picked, the right answer, and the explanation. Questions you've
    since pulled back up to 'solid' are marked recovered."""
    wrong_events = db.session.execute(
        db.select(AnswerEvent)
        .where(AnswerEvent.correct.is_(False))
        .order_by(AnswerEvent.ts.desc())
    ).scalars().all()

    recs = {
        r.question_id: r
        for r in db.session.execute(db.select(LeitnerRecord)).scalars()
    }

    items, seen = [], set()
    for ev in wrong_events:
        if ev.question_id in seen:
            continue  # keep only the most recent miss per question
        seen.add(ev.question_id)
        q = db.session.get(Question, ev.question_id)
        if q is None:
            continue
        chosen = next((o for o in q.options if o.id == ev.chosen_option_id), None)
        correct_opt = next((o for o in q.options if o.is_correct), None)
        rec = recs.get(q.id)
        items.append(
            {
                "q": q,
                "concept_label": q.concept.label,
                "chosen_html": chosen.text_html if chosen else None,
                "typed": ev.typed_cmd,
                "correct_html": correct_opt.text_html if correct_opt else q.expected_cmd,
                "explanation_html": q.explanation_html,
                # 'recovered' = climbed back to solid (box 3-4) since the miss.
                "recovered": rec is not None and rec.box >= 3,
            }
        )

    return render_template("partials/mistakes.html", items=items)


def _misconception_tally() -> list[dict]:
    """Aggregate how often each misconception has actually tripped you up.

    For every *wrong* answer we logged the option picked; if that option carries
    a misconception tag, the miss counts toward it. The result is the heart of
    the engine: not 'you got 4 wrong' but 'you've confused gzip with zip 4 times'.

    Returned newest-first by most recent hit, each with a count and the set of
    questions that can expose it (so the panel can offer a targeted drill).
    """
    # Join wrong events -> chosen option -> misconception, in one query.
    rows = (
        db.session.query(
            Option.misconception_id,
            func.count().label("n"),
            func.max(AnswerEvent.ts).label("last"),
        )
        .join(AnswerEvent, AnswerEvent.chosen_option_id == Option.id)
        .where(AnswerEvent.correct.is_(False))
        .where(Option.misconception_id.isnot(None))
        .group_by(Option.misconception_id)
        .all()
    )
    if not rows:
        return []

    # Which questions can expose each misconception (for the 'drill these' link).
    q_by_misc: dict[str, set[str]] = defaultdict(set)
    for mid, qid in db.session.execute(
        db.select(Option.misconception_id, Option.question_id).where(
            Option.misconception_id.isnot(None)
        )
    ):
        q_by_misc[mid].add(qid)

    tally = []
    for mid, n, last in rows:
        m = db.session.get(Misconception, mid)
        if m is None:
            continue
        tally.append(
            {
                "id": m.id,
                "label": m.label,
                "blurb": m.blurb,
                "count": n,
                "last": last,
                "question_count": len(q_by_misc.get(mid, ())),
            }
        )
    # Most-recently-tripped first; ties broken by higher count.
    tally.sort(key=lambda t: (t["last"], t["count"]), reverse=True)
    return tally


@bp.route("/misconceptions/view")
def misconceptions_view():
    """Render the 'broken mental models' panel from the tally."""
    return render_template(
        "partials/misconceptions.html", items=_misconception_tally()
    )


@bp.route("/reset", methods=["POST"])
def reset():
    """Wipe all spaced-recall progress and history. The page reloads after."""
    db.session.query(LeitnerRecord).delete()
    db.session.query(AnswerEvent).delete()
    db.session.commit()
    session.pop("drill", None)
    return ("", 200, {"HX-Trigger": "ccReset"})
