# Spec: storeops-agent

**Status:** In Review
**Service type:** agent-service  **Cloud:** gcp
**Owner:** AshishT9  **Created:** 2026-12-31

## Approval

| Role | Name | Decision | Date | Notes |
|---|---|---|---|---|
| Lead | | Pending | | |
| Architect | | Pending | | |

A first prototype was written before this spec. The spec then drove the restructure into the
current code. The owner asked for the code to be published before sign-off, so the approval
above is still open.

## 1. Problem and context

Small online shops answer the same order and refund messages all day. A language model can
handle most of them, but it can be talked into breaking rules, and a refund is real money. The
shop needs an assistant that is useful when the model behaves and harmless when it does not.

## 2. Goals and non-goals

**Goals**
- G-1 Answer order questions from real order data.
- G-2 Settle small, clear refunds at once and send the rest to a person.
- G-3 Keep every limit true even if the model is fully compromised.

**Non-goals**
- Moving money. Refunds are recorded; no payment provider is connected.
- Customer sign-up or sign-in. The shop's own site issues the customer token.

## 3. Consumers

The shop's website calls `/chat` for a signed-in customer. A staff tool calls `/refunds`.

## 4. Functional requirements

### FR-1 Order questions
- **Given** a signed-in customer, **when** they ask about their orders, **then** the agent
  answers from the order store.
- **When** the order belongs to someone else or does not exist, **then** both cases give the
  same answer, so order numbers cannot be probed.

### FR-2 Refund decisions
Code decides, in this order:

| Condition | Result |
|---|---|
| Amount is zero, negative, not a number, or finer than one paisa | Refused |
| Order is not delivered, or was delivered more than 7 days ago (India time) | Denied |
| Amount is more than what is left on the order | Denied |
| Order's total refunds would pass Rs 1,000 | Pending review |
| Customer had 2 or more approved refunds in 90 days | Pending review |
| Otherwise | Approved |

- **When** a refund for the order is already pending, **then** a second request is refused.

### FR-3 Staff review
- **Given** a pending refund, **when** staff approve or deny it, **then** it is applied at most
  once and the reviewer's name is stored.
- Errors: unknown refund 404; already decided 409.

### FR-4 Audit
- **When** a refund is requested or reviewed, **then** an audit event is stored in the same
  transaction.

### FR-5 Conversations
- **When** a customer sends a known `session_id`, **then** the conversation continues.
- **When** it belongs to another customer, **then** the answer is 404.

## 5. API summary

Full contract in `openapi.yaml`.

| Method | Path | Purpose | Success | Errors | FR |
|---|---|---|---|---|---|
| POST | /chat | One customer message | 200 | 401, 404, 422, 502 | FR-1, 2, 5 |
| GET | /refunds/pending | Refunds waiting for staff | 200 | 401 | FR-3 |
| POST | /refunds/{id}/review | Approve or deny | 200 | 401, 404, 409, 422 | FR-3 |
| GET | /health | Liveness | 200 | none | NFR-3 |

## 6. Data

| Entity | Key fields | Personal data |
|---|---|---|
| Order | id, customer_id, item, total_paise, refunded_paise, delivered_on | Customer id |
| Refund | id, order_id, amount_paise, reason, status, decided_by | Customer id, free text |
| Audit event | id, at, event, detail | Reviewer name |

Money is stored as whole paise.

## 7. Non-functional requirements

- NFR-1 Security: identity comes from a signed, expiring token and never from the model. Card
  numbers, emails and Indian mobile numbers are masked before the model sees a message.
- NFR-2 Containment: a compromised model cannot exceed FR-2 or reach another customer's data.
- NFR-3 Health: `/health` touches no dependency.
- NFR-4 Observability: JSON logs with a correlation id. No secrets or message text in logs.
- NFR-5 Cost: at most 8 model calls per message by default.
- NFR-6 Quality: functions of 80 lines or fewer, a test file per module, coverage of 85% or more.

## 8. Configuration and secrets

| Name | Kind | Purpose |
|---|---|---|
| APP_ENV | environment | local, dev, test or prod |
| MODEL_NAME, MAX_LLM_CALLS | environment | Model and its call limit |
| DATABASE_PATH, LOG_LEVEL | environment | Storage file and log detail |
| GOOGLE_API_KEY | secret | Gemini access |
| SESSION_SECRET | secret | Signs customer tokens |
| STAFF_TOKEN | secret | Protects the review queue |

## 9. Dependencies

Gemini: if it is down, `/chat` returns 502 and staff review keeps working.

## 10. Open questions

- Q-1 Are 7 days, Rs 1,000 and 2 refunds in 90 days right for a real shop?
- Q-2 Which sign-in should staff use in place of the shared token?
- Q-3 How long should refund reasons and audit events be kept?

## Change log

| Date | Change |
|---|---|
| 2026-12-31 | First version |
