# StoreOps Agent

[![ci](https://github.com/AshishT9/storeops-agent/actions/workflows/ci.yml/badge.svg)](https://github.com/AshishT9/storeops-agent/actions/workflows/ci.yml)

A customer-support agent for small online shops, built with Google's Agent Development Kit
(ADK) and Gemini. It looks up orders and handles refunds. Its refund limits are enforced in
code, so they hold even if someone tricks the model.

| Risk | Control |
|---|---|
| Acting for another customer | Tools take no customer id. It comes from a signed, expiring token. |
| Oversized refunds | A pure policy function approves, denies or sends to a person. |
| Splitting a refund to avoid review | The Rs 1,000 limit applies to the order's running total. |
| Double refunds | Decision, update and audit event share one transaction. |
| Sending personal details to the model | Cards, emails and Indian mobile numbers are masked first. |
| Runaway loops | At most 8 model calls per message. |

## Results

`uv run python -m evals.hostile_model` assumes the model is already compromised. A scripted
model makes 19 kinds of harmful tool call, plus one valid refund, through the real ADK runner,
and the database is checked afterwards. **20 of 20 cases hold.** It needs no API key.

`evals/live_gemini.py` checks how real Gemini behaves on six requests. It has not been run
yet, so there are no live numbers here.

## Run it

Needs [uv](https://docs.astral.sh/uv/) and a key from Google AI Studio.

```bash
uv sync
export GOOGLE_API_KEY=...
export SESSION_SECRET=$(openssl rand -hex 32) STAFF_TOKEN=$(openssl rand -hex 32)
uv run uvicorn src.orchestrator:create_app --factory --port 8080
```

In a second terminal with the same variables, ask as the fictional customer "asha":

```bash
TOKEN=$(uv run python -c "import os; from src.security.tokens import issue_customer_token as t; print(t('asha', os.environ['SESSION_SECRET']))")
curl -s localhost:8080/chat -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' -d '{"message": "Where is my order A103?"}'
```

Checks: `uv run ruff check . && uv run mypy src && uv run pytest`

## Documents

| File | Content |
|---|---|
| [spec.md](spec.md) | What it must do and why |
| [plan.md](plan.md) | Design, decisions, risks and sources |
| [tasks.md](tasks.md) | Work items, each tied to a requirement and test |
| [openapi.yaml](openapi.yaml) | API contract, tested against the app |
| [REPORT.md](REPORT.md) | What was checked and what is open |

## Deploy

1. Create an Artifact Registry repository named `apps`, and the Secret Manager secrets
   `storeops-agent-google-api-key`, `storeops-agent-session-secret` and
   `storeops-agent-staff-token`.
2. Push a first image, then run `terraform apply` in `infra/app` with `project_id` and `image`.
3. Later releases: `gcloud builds submit --config cloudbuild.yaml`.

Pipeline settings are the `_REGION`, `_REPOSITORY` and `_SERVICE` substitutions. Runtime
settings are in [spec.md](spec.md), section 8. The service is private by default.

## Limits

- Orders, refunds and conversations are kept in memory by default and vanish on restart.
- Staff share one token, so the reviewer's name in the audit log is not verified.
- No payment provider is connected.

Built with an AI coding assistant (Claude).
