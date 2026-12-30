# CLAUDE.md: storeops-agent

## Workflow
Change `spec.md` or `plan.md` first for any behaviour change, get approval, update `tasks.md`,
then code. Record deviations in `plan.md`.

## Rules
- Refund limits live in `src/refunds/policy.py`, never only in the prompt.
- No tool may accept a customer id. Add a case to `evals/hostile_model.py` for every new tool.
- Only `src/config/config.py` reads the environment.
- Routers call services; only repositories hold SQL.
- Pin packages with `==` and run `uv lock`.
- Log outcomes with module loggers. Never log secrets, tokens or message text.
- Turn I/O failures into a domain error from `src/utils/exceptions.py`.
- Functions stay within 80 lines, and every module has `tests/.../test_<module>.py`.
- `/health` touches nothing. The port is 8080 everywhere.

## Commands
- `uv sync`
- `uv run ruff check . && uv run ruff format --check . && uv run mypy src`
- `uv run pytest --cov=src`
- `uv run python -m evals.hostile_model`
- `uv run python -m scripts.export_openapi` after an API change
