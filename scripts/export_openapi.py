"""Write openapi.yaml from the running app's own schema."""

from pathlib import Path

import yaml

from src.orchestrator import create_app
from tests.support import make_settings

if __name__ == "__main__":
    schema = create_app(make_settings()).openapi()
    target = Path(__file__).resolve().parent.parent / "openapi.yaml"
    target.write_text(yaml.safe_dump(schema, sort_keys=False, allow_unicode=True))
