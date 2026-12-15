"""Entry point for gunicorn (production) and `python wsgi.py` (local dev)."""
from recipekeeper import create_app

app = create_app()

if __name__ == "__main__":
    app.run(debug=True, port=5000)
