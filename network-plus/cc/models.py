"""
Database models for the Command Center quiz app.

This is the server-side home for everything the old single-file docs kept in
localStorage. Instead of a `{ qid: {b, t} }` blob in the browser, each piece of
state gets a real, queryable table:

  Concept        - a scored idea (the heat-map groups by these)
  Section        - one numbered chapter of the doc, with its body HTML
  Question       - a single check; multiple-choice, scenario, OR a terminal task
  Option         - one answer choice for an mc/scn question (term questions skip these)
  LeitnerRecord  - the spaced-recall state for a question (box 1-4 + last promotion time)
  AnswerEvent    - an append-only log of every answer, used to draw the review calendar

Single-user app: there is no `user_id` anywhere. Add one (plus auth) only if the
app ever needs to keep separate progress per person.
"""

from datetime import datetime, timezone

from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import Boolean, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


def utcnow() -> datetime:
    """Timezone-aware UTC 'now'. Used as the default timestamp everywhere so the
    Leitner schedule compares apples to apples regardless of server locale."""
    return datetime.now(timezone.utc)


class Base(DeclarativeBase):
    """Single declarative base for all models (SQLAlchemy 2.x style)."""
    pass


# The extension object. We do NOT bind it to an app here — that happens in the
# application factory via db.init_app(app), which keeps the app importable and
# testable without a live Flask context.
db = SQLAlchemy(model_class=Base)


class Concept(db.Model):
    """A scored idea. Questions point at a concept; the heat map colours by the
    WEAKEST Leitner box among all questions tagged with that concept."""
    __tablename__ = "concept"

    # kebab-case, stable forever (e.g. "ports-protocols"). Used as the FK target.
    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    # Human-readable name shown on the heat map (e.g. "Ports & Protocols").
    label: Mapped[str] = mapped_column(String(120), nullable=False)

    questions: Mapped[list["Question"]] = relationship(back_populates="concept")


class ConceptEdge(db.Model):
    """A prerequisite edge in the knowledge map: `concept_id` builds on `prereq_id`.
    Concepts form a DAG (a concept may have several prerequisites), which is why
    this is its own table rather than a single column on Concept."""
    __tablename__ = "concept_edge"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    concept_id: Mapped[str] = mapped_column(ForeignKey("concept.id"), nullable=False)
    prereq_id: Mapped[str] = mapped_column(ForeignKey("concept.id"), nullable=False)


class Section(db.Model):
    """One numbered chapter of the doc. Holds its own rendered body HTML so the
    page is assembled from the DB rather than a static template."""
    __tablename__ = "section"

    # "s1", "s2", ... matches the old data-sec anchors and the question id prefix.
    id: Mapped[str] = mapped_column(String(16), primary_key=True)
    # Display number shown in the section badge and TOC, e.g. "01".
    num: Mapped[str] = mapped_column(String(8), nullable=False)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    # The grey one-liner under the heading.
    tagline: Mapped[str] = mapped_column(String(300), default="")
    # Controls render + TOC order. Lower = earlier.
    order_index: Mapped[int] = mapped_column(Integer, default=0)
    # The section's teaching content as ready-to-render HTML (terminal blocks,
    # breakdowns, callouts, etc. — authored per doc).
    body_html: Mapped[str] = mapped_column(Text, default="")

    questions: Mapped[list["Question"]] = relationship(
        back_populates="section", order_by="Question.id"
    )


class Question(db.Model):
    """A single check. `qtype` decides how it renders and how it's graded:

        "mc"   - multiple choice          -> uses Option rows, one is_correct
        "scn"  - scenario/troubleshooting -> uses Option rows, one is_correct
        "term" - terminal command entry   -> NO options; user types into xterm.js
                 and we compare against `expected_cmd` (see cc/grading.py)
    """
    __tablename__ = "question"

    # Stable forever: "s{section}q{n}". Leitner records hang off this id.
    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    section_id: Mapped[str] = mapped_column(ForeignKey("section.id"), nullable=False)
    concept_id: Mapped[str] = mapped_column(ForeignKey("concept.id"), nullable=False)
    qtype: Mapped[str] = mapped_column(String(8), nullable=False)

    prompt_html: Mapped[str] = mapped_column(Text, nullable=False)
    # 1-2 sentences on the underlying idea; always shown after answering.
    explanation_html: Mapped[str] = mapped_column(Text, default="")

    # --- terminal-question fields (null for mc/scn) ---
    # The canonical correct command. Grading is flag-order-insensitive and tolerant
    # of extra whitespace; see cc/grading.py for the exact rules.
    expected_cmd: Mapped[str | None] = mapped_column(Text, nullable=True)
    # What to print as the shell prompt in the emulator, e.g. "you@cc:~$".
    term_prompt: Mapped[str | None] = mapped_column(String(64), nullable=True)

    # --- hotspot-question field (null otherwise) ---
    # qtype == "hotspot": relative path under static/, e.g. "img/sample-diagram.svg".
    # The question's Options carry the clickable regions (region_* on Option).
    image_path: Mapped[str | None] = mapped_column(String(255), nullable=True)

    section: Mapped["Section"] = relationship(back_populates="questions")
    concept: Mapped["Concept"] = relationship(back_populates="questions")
    options: Mapped[list["Option"]] = relationship(
        back_populates="question",
        order_by="Option.order_index",
        cascade="all, delete-orphan",
    )


class Option(db.Model):
    """One answer choice for an mc/scn question. `feedback` is shown per-option
    only on a miss; the correct one is always marked.

    A distractor may also carry a `misconception_id`: the named broken mental
    model that picking it reveals. Correct options and throwaway distractors
    leave it null — not every wrong answer encodes a specific misconception."""
    __tablename__ = "option"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    question_id: Mapped[str] = mapped_column(ForeignKey("question.id"), nullable=False)
    text_html: Mapped[str] = mapped_column(Text, nullable=False)
    is_correct: Mapped[bool] = mapped_column(Boolean, default=False)
    feedback_html: Mapped[str] = mapped_column(Text, default="")
    # Stored order; the client shuffles at render so positions can't be memorised.
    order_index: Mapped[int] = mapped_column(Integer, default=0)
    # Optional: the misconception this distractor exposes (null = none).
    misconception_id: Mapped[str | None] = mapped_column(
        ForeignKey("misconception.id"), nullable=True
    )

    # --- hotspot regions (null for non-hotspot options) ---
    # A rectangular clickable zone as PERCENTAGES of the diagram (0-100), so it
    # scales with the responsive image. Click-grading reuses is_correct.
    region_x: Mapped[float | None] = mapped_column(Float, nullable=True)  # left
    region_y: Mapped[float | None] = mapped_column(Float, nullable=True)  # top
    region_w: Mapped[float | None] = mapped_column(Float, nullable=True)  # width
    region_h: Mapped[float | None] = mapped_column(Float, nullable=True)  # height

    question: Mapped["Question"] = relationship(back_populates="options")
    misconception: Mapped["Misconception | None"] = relationship()


class Misconception(db.Model):
    """A named broken mental model — the specific wrong belief that picking a
    given distractor reveals (e.g. 'gzip and .zip are the same thing'). Several
    distractors across different questions can point at the same misconception,
    which is what lets the engine say 'you've fallen for this 4 times'.

    `label` is a short name; `blurb` states the wrong belief and the correction
    in a sentence, shown at the moment of a miss and in the review panel."""
    __tablename__ = "misconception"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)  # kebab-case
    label: Mapped[str] = mapped_column(String(120), nullable=False)
    blurb: Mapped[str] = mapped_column(Text, default="")


class LeitnerRecord(db.Model):
    """Spaced-recall state for one question. Mirrors the old `{ b, t }` record:
    `box` is the Leitner box (1-4), `last_ts` is the time of the last promotion.
    A row only exists once a question has been answered at least once."""
    __tablename__ = "leitner"

    question_id: Mapped[str] = mapped_column(
        ForeignKey("question.id"), primary_key=True
    )
    box: Mapped[int] = mapped_column(Integer, default=1)
    last_ts: Mapped[datetime] = mapped_column(default=utcnow)


class AnswerEvent(db.Model):
    """Append-only log of every answer. Powers the review calendar, the mistake
    log, and (later) misconception aggregation. Never updated in place.

    Beyond right/wrong we record WHAT was answered: the option id picked for an
    mc/scn question, or the command typed for a terminal question. That's the
    raw material the mistake log and the v2 misconception engine both need."""
    __tablename__ = "answer_event"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    question_id: Mapped[str] = mapped_column(ForeignKey("question.id"), nullable=False)
    correct: Mapped[bool] = mapped_column(Boolean, nullable=False)
    # Which option was chosen (mc/scn). Plain int, no FK constraint, so the
    # idempotent ALTER that adds this column to existing DBs stays trivial.
    chosen_option_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    # The exact command typed (terminal questions only).
    typed_cmd: Mapped[str | None] = mapped_column(Text, nullable=True)
    ts: Mapped[datetime] = mapped_column(default=utcnow)
