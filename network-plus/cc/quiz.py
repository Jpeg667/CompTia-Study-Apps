"""
Quiz domain logic: the Leitner schedule, the anti-inflation scoring rule, the
heat-map state mapping, and terminal-command grading.

All of this used to live in the page's <script>. Moving it server-side means the
rules are enforced in one place and can't be gamed by editing localStorage. The
behaviour is a faithful port of the locked spec:

  • boxes 1-4, waits 0 / 1 / 3 / 7 days
  • first-ever correct      -> box 2
  • correct AND due         -> promote one box (cap 4), restamp time
  • correct but NOT due     -> record nothing  (the anti-inflation rule)
  • any wrong answer        -> back to box 1
"""

from datetime import timedelta

from .models import AnswerEvent, LeitnerRecord, db, utcnow

# Days a question must wait in each box before it's "due" again.
WAIT_DAYS = {1: 0, 2: 1, 3: 3, 4: 7}


def is_due(rec: LeitnerRecord | None) -> bool:
    """A question is due if it's never been answered, or enough time has passed
    since its last promotion for its current box."""
    if rec is None:
        return True  # never answered = due by definition
    wait = timedelta(days=WAIT_DAYS.get(rec.box, 0))
    return (utcnow() - _aware(rec.last_ts)) >= wait


def _aware(dt):
    """SQLite hands datetimes back without tzinfo; treat naive values as UTC so
    the comparison in is_due() doesn't raise."""
    if dt.tzinfo is None:
        from datetime import timezone
        return dt.replace(tzinfo=timezone.utc)
    return dt


def next_due(rec: LeitnerRecord | None):
    """When a question will next become due, as a timezone-aware datetime.

    A never-answered (or currently overdue) question returns 'now'. Used by the
    review forecast to bucket upcoming reviews into today / tomorrow / this week.
    """
    if rec is None:
        return utcnow()
    return _aware(rec.last_ts) + timedelta(days=WAIT_DAYS.get(rec.box, 0))


def record_answer(
    question_id: str,
    correct: bool,
    chosen_option_id: int | None = None,
    typed_cmd: str | None = None,
) -> dict:
    """Apply the Leitner rules for one answer and log the event.

    `chosen_option_id` / `typed_cmd` capture WHAT was answered so the mistake log
    and misconception engine can reconstruct it later. They're logged on every
    event, right or wrong.

    Returns a small dict describing what happened, so the route can tell the
    client whether the box actually moved (useful for the 'no victory laps'
    feedback and for deciding when to fire confetti).
    """
    rec = db.session.get(LeitnerRecord, question_id)
    promoted = False

    if correct:
        if rec is None:
            # First-ever correct: straight to box 2 (one spaced win banked).
            rec = LeitnerRecord(question_id=question_id, box=2, last_ts=utcnow())
            db.session.add(rec)
            promoted = True
        elif is_due(rec):
            # Correct AND due: earn a promotion, cap at box 4, restamp.
            rec.box = min(rec.box + 1, 4)
            rec.last_ts = utcnow()
            promoted = True
        # Correct but NOT due: a same-session victory lap. Record nothing — this
        # is the anti-inflation rule that keeps the schedule honest.
    else:
        # Any miss knocks the question all the way back to box 1, due immediately.
        if rec is None:
            rec = LeitnerRecord(question_id=question_id, box=1, last_ts=utcnow())
            db.session.add(rec)
        else:
            rec.box = 1
            rec.last_ts = utcnow()

    # Append to the history log regardless (powers calendar + mistake log).
    db.session.add(
        AnswerEvent(
            question_id=question_id,
            correct=correct,
            chosen_option_id=chosen_option_id,
            typed_cmd=typed_cmd,
        )
    )
    db.session.commit()

    return {"correct": correct, "promoted": promoted, "box": rec.box}


def state_for(boxes: list[int]) -> int:
    """Map a set of Leitner boxes to a heat-map state, using the WEAKEST box:
        0 = untested (gray)   1 = shaky (red)
        2 = learning (amber)  3 = solid (green, box 3 or 4)
    No percentages — sample sizes are too small to be honest."""
    if not boxes:
        return 0
    return min(3, min(boxes))


def grade_terminal(typed: str, expected: str) -> bool:
    """Grade a terminal-command answer.

    Real commands have wiggle room a string compare would punish unfairly, so we
    normalise both sides into "the program + an unordered set of pieces" before
    comparing. The normalisation, by example:

        tar -xzvf f.tgz -C ./out
          -> program "tar"
          -> pieces  {x, z, v, f, "f.tgz", "C", "./out"}

    Two rules do the work:
      • whitespace is collapsed and order is ignored (a set), so `tar -xzf f`
        and `tar -f f -xz` match — flag/operand order rarely matters here.
      • a short-flag CLUSTER like `-xzvf` is split into individual letters, so
        `tar -xzf`, `tar -zxf`, and `tar -x -z -f` all compare equal. Without
        this, a learner who reorders the letters inside one dash would be
        marked wrong, which isn't the skill we're checking.

    Kept whole (not split): long options (`--foo`), values, paths, and anything
    that isn't a pure single-dash letter run. This is intentionally lenient —
    we're checking the learner reached for the right tool with the right
    switches, not policing exact keystroke order. Tighten per-question later if
    a topic genuinely needs strict ordering.
    """
    def pieces(s: str) -> tuple[str, frozenset[str]]:
        tokens = s.strip().split()
        if not tokens:
            return ("", frozenset())
        program, rest = tokens[0], tokens[1:]
        out: set[str] = set()
        for tok in rest:
            # A short-flag cluster: one leading dash, then only letters.
            if len(tok) > 1 and tok[0] == "-" and tok[1] != "-" and tok[1:].isalpha():
                out.update(tok[1:])  # add each flag letter on its own
            else:
                out.add(tok)  # long option, value, path, etc. — keep whole
        return (program, frozenset(out))

    return pieces(typed) == pieces(expected)
