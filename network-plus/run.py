"""Run the Command Center app.

    python run.py            # serves on http://127.0.0.1:5000
    flask --app run run      # alternative, via the Flask CLI
"""

from cc import create_app

app = create_app()

if __name__ == "__main__":
    # debug=True gives auto-reload + tracebacks while developing. Turn it off
    # (or set FLASK_DEBUG=0) before exposing this anywhere beyond your machine.
    app.run(host="127.0.0.1", port=5000, debug=True)
