from datetime import date

from src.config.config import Settings

TODAY = date(2026, 12, 31)
SECRET = "test-session-secret-" + "x" * 16
STAFF = "test-staff-token-" + "x" * 16


def make_settings(**changes):
    return Settings(app_env="test", session_secret=SECRET, staff_token=STAFF, **changes)
