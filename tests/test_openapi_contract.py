from pathlib import Path

import yaml


def test_committed_contract_matches_the_app(client):
    """If this fails after an intended change, run: uv run python -m scripts.export_openapi"""
    committed = Path(__file__).resolve().parent.parent / "openapi.yaml"
    assert yaml.safe_load(committed.read_text()) == client.app.openapi()
