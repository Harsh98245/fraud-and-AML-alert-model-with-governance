import os

from fraudaml.config import get_runtime_settings


def test_runtime_settings_read_environment(monkeypatch):
    monkeypatch.setenv("HOST", "127.0.0.1")
    monkeypatch.setenv("PORT", "8123")
    monkeypatch.setenv("DATABASE_URL", "sqlite:///tmp/test.db")
    settings = get_runtime_settings()
    assert settings.host == "127.0.0.1"
    assert settings.port == 8123
    assert settings.database_url == "sqlite:///tmp/test.db"
