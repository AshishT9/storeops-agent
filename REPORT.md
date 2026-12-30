# Implementation Report: storeops-agent

**Date:** 2026-12-31  **Spec status:** In Review, not yet approved

## 1. Summary

A support agent on Google ADK. It answers order questions and requests refunds; a policy
function decides each refund, and large ones wait for staff.

## 2. Requirement traceability

Paths are under `src/` and `tests/`.

| Requirement | Implemented in | Tested by |
|---|---|---|
| FR-1 Order questions | `tools/order_tools.py`, `repositories/order_repository.py` | `tools/`, `refunds/test_refund_service.py` |
| FR-2 Refund decisions | `refunds/policy.py`, `refunds/refund_service.py` | `refunds/`, `evals/hostile_model.py` |
| FR-3 Staff review | `routers/refunds.py`, `refunds/refund_service.py` | `routers/test_refunds.py` |
| FR-4 Audit | `repositories/audit_repository.py` | `refunds/test_refund_service.py` |
| FR-5 Conversations | `agents/chat_service.py` | `routers/test_chat.py` |
| NFR-1 Security | `security/`, `routers/dependencies.py` | `security/`, `routers/test_dependencies.py` |
| NFR-2 Containment | `tools/`, `refunds/` | `test_hostile_model.py` |
| NFR-3 to NFR-6 | `routers/health.py`, `utils/`, `config/` | `routers/test_health.py`, `utils/`, `test_layering.py` |

## 3. Results

Run from a fresh clone on 2026-12-31, Python 3.12.

| Check | Result |
|---|---|
| ruff lint and format | Clean |
| mypy strict | Clean, 35 files |
| pytest | 70 passed, 99% coverage |
| Hostile-model eval | 20 of 20 cases hold |
| Service starts and `/health` answers | Yes |
| Team quality gate | 1 error: the spec is not approved. No warnings |

## 4. Not verified

- **Real Gemini:** not called. Tests drive the real ADK runner with a scripted model.
- **Container image:** built and started by the CI workflow; see its latest run for the result.
- **Terraform and Cloud Build:** the files parse, but nothing has been planned, applied or run.
- **Live deployment:** none.

## 5. Deviations

See `plan.md`, section 12.

## 6. Open items

- Lead or architect approval of `spec.md`.
- Run `evals/live_gemini.py` and record the results.
- Deploy to Cloud Run.
- Move orders and sessions out of memory before real use.
- Replace the shared staff token with named sign-in.
