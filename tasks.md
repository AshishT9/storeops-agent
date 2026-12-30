# Tasks: storeops-agent

| Done | Task | Covers | Test |
|---|---|---|---|
| [x] | T-1 Project files and lockfile | NFR-6 | CI install |
| [x] | T-2 Validated settings | NFR-1 | `config/test_config.py` |
| [x] | T-3 JSON logs and correlation ids | NFR-4 | `utils/test_logging.py`, `utils/test_middleware.py` |
| [x] | T-4 Domain errors | FR-3 | `utils/test_exceptions.py` |
| [x] | T-5 Health endpoint | NFR-3 | `routers/test_health.py` |
| [x] | T-6 Refund policy | FR-2 | `refunds/test_policy.py` |
| [x] | T-7 Repositories and transactions | FR-2, FR-4 | `repositories/` |
| [x] | T-8 Refund service | FR-1 to FR-4 | `refunds/test_refund_service.py` |
| [x] | T-9 Tokens and masking | NFR-1 | `security/` |
| [x] | T-10 Order tools and agent | FR-1, FR-2 | `tools/`, `agents/test_storeops_agent.py` |
| [x] | T-11 Chat service | FR-5, NFR-5 | `agents/test_chat_service.py` |
| [x] | T-12 Routers and contract | FR-1 to FR-5 | `routers/`, `test_openapi_contract.py` |
| [x] | T-13 Hostile-model eval | NFR-2 | `test_hostile_model.py` |
| [x] | T-14 Dockerfile, Terraform, pipelines | | See `REPORT.md` for what was run |
| [ ] | T-15 Run the live Gemini eval and record results | G-1, G-2 | `evals/live_gemini.py` |
| [ ] | T-16 Deploy to Cloud Run | | Health check on the live URL |
| [ ] | T-17 Lead or architect approval | | `spec.md` |
