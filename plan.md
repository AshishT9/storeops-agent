# Plan: storeops-agent

Implements `spec.md`.

## 1. Services

| Concern | Choice | Why |
|---|---|---|
| Compute | Cloud Run | Runs one container with no servers to manage |
| Agent framework | Google ADK with Gemini | Tool calling, sessions and call limits are built in |
| Config | Environment variables set at deploy | Few settings; a config store would add a call at startup |
| Secrets | Secret Manager, exposed as environment variables | No secret in the image or repository |
| Logs | JSON on stdout to Cloud Logging | No agent or library needed |
| Infrastructure | Terraform in `infra/app` | Repeatable |
| CI | GitHub Actions | Results are public beside the code |
| Deploy | Cloud Build, `cloudbuild.yaml` | Runs inside the project with its own identity |
| Data | SQLite | Enough for a demo; see section 9 |

## 2. Architecture

```mermaid
flowchart LR
  C[Customer] -->|signed token| Chat["/chat"]
  Chat --> Mask[Mask contact details]
  Mask --> Agent[ADK agent and Gemini]
  Agent -->|tool calls| Tools[Order tools]
  Tools --> Service[Refund service]
  Staff -->|staff token| Review["/refunds"] --> Service
  Service --> Policy[Refund policy]
  Service --> DB[(Orders, refunds, audit)]
```

Everything right of the agent is ordinary code. The model can only ask.

## 3. Layout

```
evals/hostile_model.py
evals/live_gemini.py
evals/scripted_model.py
infra/app/main.tf
infra/app/variables.tf
src/agents/chat_service.py
src/agents/storeops_agent.py
src/config/config.py
src/orchestrator.py
src/refunds/demo_orders.py
src/refunds/models.py
src/refunds/policy.py
src/refunds/refund_service.py
src/repositories/audit_repository.py
src/repositories/database.py
src/repositories/order_repository.py
src/repositories/refund_repository.py
src/routers/chat.py
src/routers/dependencies.py
src/routers/health.py
src/routers/refunds.py
src/schemas/chat_schema.py
src/schemas/error_schema.py
src/schemas/refund_schema.py
src/security/redaction.py
src/security/tokens.py
src/tools/order_tools.py
src/utils/exceptions.py
src/utils/logging.py
src/utils/middleware.py
```

`tests/` mirrors `src/`.

## 4. Module responsibilities

| Module | Owns | Must not |
|---|---|---|
| `orchestrator.py` | Building the app | Hold endpoint logic |
| `routers/` | HTTP in and out | Touch storage, tools or the model |
| `agents/` | Agent definition and running a message | Decide refunds |
| `tools/` | What the model may call | Accept a customer id |
| `refunds/policy.py` | The refund rules, as a pure function | Do I/O |
| `refunds/refund_service.py` | Use cases and transactions | Know about HTTP or the model |
| `repositories/` | SQL | Hold business rules |
| `security/` | Tokens and masking | Do I/O |
| `config/` | Reading the environment | Be bypassed |

## 5. Request flows

- **`POST /chat`**: check token, open session, mask, run the agent (at most `MAX_LLM_CALLS`),
  return the reply. Each tool call goes through `RefundService`.
- **`POST /refunds/{id}/review`**: check staff token, then in one transaction check the refund
  is pending, mark it, update the order and write the audit event.

## 6. Key decisions

| Decision | Reason |
|---|---|
| Tools read the customer from the ADK session | A tricked model has no parameter to forge |
| The limit applies to the order's running total | Splitting a refund cannot avoid review |
| Decision, update and audit share a transaction | Parallel requests cannot refund twice |
| The database also forbids refunds above the order total | A second barrier if the code is wrong |
| Evals script a hostile model through the real ADK runner | Tests the limits, not the model's manners |

## 7. Error model

| Error | Status | When |
|---|---|---|
| AuthenticationError | 401 | Token missing, forged or expired |
| NotFoundError | 404 | Unknown, or not the caller's |
| ConflictError | 409 | Refund already pending or decided |
| UpstreamServiceError | 502 | Gemini or storage failed |
| ConfigError | startup | A setting is missing or invalid |

## 8. Tests

Unit tests per module, `openapi.yaml` compared with the app, architecture rules in
`tests/test_layering.py`, and `evals/hostile_model.py`. `evals/live_gemini.py` needs a key and
runs by hand.

## 9. Risks

| Risk | Mitigation |
|---|---|
| Orders and sessions are lost on restart, and only one instance can run | Terraform fixes the service at one instance. Move to Cloud SQL and a persistent ADK session service before real use |
| Shared staff token | Named sign-in (spec Q-2) |
| `gemini-flash-latest` can change behaviour | Pin `MODEL_NAME`; rerun the live eval |
| Masking misses unusual formats | It is one layer; do not log messages |

## 10. Dependencies

| Package | Version | Group |
|---|---|---|
| google-adk | 2.17.1 | runtime |
| fastapi | 0.170.8 | runtime |
| pydantic | 2.14.4 | runtime |
| uvicorn | 0.58.0 | runtime |
| httpx, mypy, pytest, pytest-cov, pyyaml, ruff, types-pyyaml | see `pyproject.toml` | dev |

`uv.lock` pins everything else.

## 11. Official documentation consulted

| URL | Decision it informed | Retrieved |
|---|---|---|
| https://docs.cloud.google.com/run/docs/container-contract | Listen on 0.0.0.0 at `PORT`, 8080 by default | 2026-12-31 |
| https://docs.cloud.google.com/run/docs/configuring/services/secrets | Expose Secret Manager secrets as environment variables | 2026-12-31 |
| https://docs.cloud.google.com/run/docs/samples/cloudrun-connect-cloud-sql-parent-tag | `secret_key_ref` in Terraform | 2026-12-31 |
| https://cloud.google.com/run/docs/samples/cloudrun-service-configuration-min-instances | Minimum instances in Terraform | 2026-12-31 |
| https://adk.dev/agents/models/google-gemini/ | `gemini-flash-latest` as the default model | 2026-12-31 |
| https://pypi.org | Package versions | 2026-12-31 |

These were read as search extracts, not full pages.

## 12. Deviations from the team standard

| Deviation | Reason |
|---|---|
| Code published before approval | Owner's request on 2026-12-31 |
| No `config_reader.py` or Parameter Manager | Few settings; see section 1 |
| Repository name has no cloud suffix | Repository already existed |
| No CORS setup | No browser calls this API from another origin |
| Quality gate script is not in CI | It is not part of this repository; `tests/test_layering.py` covers its main rules |
