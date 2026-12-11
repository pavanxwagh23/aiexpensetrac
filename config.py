import os
from dotenv import load_dotenv

# Always prefer values from .env over stale process env (e.g. empty key from earlier start)
load_dotenv(override=True)

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

class Config:
    """Base configuration — all secrets come from .env, never hard-coded here."""
    SECRET_KEY = os.environ.get('SECRET_KEY', 'smart-expense-tracker-dev-secret-key-2026')
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        'DATABASE_URL',
        f"sqlite:///{os.path.join(BASE_DIR, 'instance', 'expense_tracker.db')}"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    WTF_CSRF_ENABLED = True
    WTF_CSRF_TIME_LIMIT = None  # Prevent CSRF session expiration issues during testing

    # Global Gemini API key — set this in .env, never store per user in the database
    GEMINI_API_KEY = os.environ.get('GEMINI_API_KEY', '')
