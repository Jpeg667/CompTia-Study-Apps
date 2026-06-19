"""
Application factory.

Keeping app creation in a function (rather than a module-level `app = Flask()`)
means we can build throwaway apps for tests, point them at a different database,
and avoid import-time side effects. `flask run` and run.py both call this.
"""

import os

from flask import Flask

from .models import db


def create_app(test_config: dict | None = None) -> Flask:
    # templates/ and static/ live at the project root, one level up from this
    # package, so point Flask at them explicitly.
    here = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(here)

    app = Flask(
        __name__,
        template_folder=os.path.join(project_root, "templates"),
        static_folder=os.path.join(project_root, "static"),
        instance_path=os.path.join(project_root, "instance"),
    )

    # An absolute SQLite path keeps the DB location predictable no matter where
    # the process is launched from.
    db_path = os.path.join(app.instance_path, "cc.sqlite")
    app.config.from_mapping(
        # Used to sign the session cookie that holds the drill queue. For a
        # single-user local app a static dev key is fine; override via env for
        # anything exposed beyond localhost.
        SECRET_KEY=os.environ.get("CC_SECRET_KEY", "dev-command-center-key"),
        SQLALCHEMY_DATABASE_URI=f"sqlite:///{db_path}",
    )
    if test_config:
        app.config.update(test_config)

    os.makedirs(app.instance_path, exist_ok=True)

    db.init_app(app)

    from .routes import bp
    app.register_blueprint(bp)

    with app.app_context():
        db.create_all()
        # Bring older databases up to the current schema without a wipe.
        _ensure_schema()
        # Seed a sample doc on first run so the app has something to show.
        from .seed import seed_if_empty
        seed_if_empty()

    return app


def _ensure_schema() -> None:
    """Add columns introduced after a DB was first created.

    `db.create_all()` only creates *missing tables* — it never alters an existing
    one. So when we add a column to a model, databases created before that change
    won't have it. SQLite's `ALTER TABLE ... ADD COLUMN` is cheap and safe, and
    checking `PRAGMA table_info` first makes this a no-op on up-to-date DBs. This
    keeps a returning user's spaced-recall progress intact across upgrades.
    """
    from sqlalchemy import text

    # Map of table -> {column: SQL type} that newer code expects to exist.
    wanted = {
        "answer_event": {
            "chosen_option_id": "INTEGER",
            "typed_cmd": "TEXT",
        },
        "option": {
            "misconception_id": "VARCHAR",
            "region_x": "REAL",
            "region_y": "REAL",
            "region_w": "REAL",
            "region_h": "REAL",
        },
        "question": {
            "image_path": "VARCHAR",
        },
    }
    for table, columns in wanted.items():
        existing = {
            row[1]  # PRAGMA table_info columns: (cid, name, type, ...)
            for row in db.session.execute(text(f"PRAGMA table_info({table})"))
        }
        if not existing:
            continue  # table doesn't exist yet; create_all will have made it fresh
        for col, sqltype in columns.items():
            if col not in existing:
                db.session.execute(
                    text(f"ALTER TABLE {table} ADD COLUMN {col} {sqltype}")
                )
    db.session.commit()
