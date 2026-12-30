import pytest

from src.config.config import get_settings
from src.utils.exceptions import ConfigError
from tests.support import SECRET, STAFF


@pytest.fixture(autouse=True)
def clean_environment(monkeypatch):
    for name in ("APP_ENV", "GOOGLE_API_KEY", "GEMINI_API_KEY", "GOOGLE_GENAI_USE_VERTEXAI"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("SESSION_SECRET", SECRET)
    monkeypatch.setenv("STAFF_TOKEN", STAFF)
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()


def test_reads_environment(monkeypatch):
    monkeypatch.setenv("MAX_LLM_CALLS", "3")
    assert get_settings().max_llm_calls == 3
    assert SECRET not in repr(get_settings())


def test_names_the_bad_setting_without_its_value(monkeypatch):
    monkeypatch.setenv("SESSION_SECRET", "short-value")
    with pytest.raises(ConfigError, match="SESSION_SECRET") as error:
        get_settings()
    assert "short-value" not in str(error.value)


def test_production_needs_gemini_credentials(monkeypatch):
    monkeypatch.setenv("APP_ENV", "prod")
    with pytest.raises(ConfigError, match="GOOGLE_API_KEY"):
        get_settings()
