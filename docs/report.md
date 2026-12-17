# ScamShield India - Test Report (BCS515B Phase 1)

> Fill failure cases and metrics only from real `run_tests.py` / manual test results.

## 1. PEAS
- **Performance measure:** Correct in-scope answers/refusals, safe scam guidance (risk/red flags/next step), no secret leakage, no hallucinated facts, low latency (<5s typical), proper "I don't know"/can't-verify behavior.
- **Environment:** Web chat (browser) + FastAPI backend + OpenAI Responses API + local SQLite + curated `data/knowledge.md`.
- **Actuators:** Chat responses (text), DB logs, feedback recording.
- **Sensors:** User messages via web UI/API, knowledge file content, conversation history (last N turns), environment config.

## 2. Environment properties
- **Partially observable:** Cannot verify live links/accounts/news/transactions; sees only user text.
- **Stochastic:** LLM outputs can vary; network/API latency/failures.
- **Sequential:** Multi-turn context affects responses.
- **Dynamic (limited):** User can send new messages; knowledge changes only when file edited.
- **Discrete:** Text messages/events.
- **Single-agent (system):** One assistant serving one user session at a time.

## 3. Agent structure
- Goal-based / rule-constrained domain agent.
- Structured system prompt (persona + scope + safety) + runtime knowledge injection + bounded session memory.
- No autonomous tool actions beyond the OpenAI response call.

## 4. Architecture
```mermaid
flowchart LR
  U[User Browser\nHTML/CSS/JS] -->|POST /api/chat| API[FastAPI Backend]
  API --> M[Mask PII\nkeep 1930/links]
  M --> P[Prompt Builder\nsystem_prompt.txt + knowledge.md]
  M --> DB[(SQLite)]
  P --> O[OpenAI Responses API]
  MEM[Session Memory\nlast N turns] --> P
  O --> API
  API --> DB
  API --> U
```

## 5. API used
- Official `openai` Python SDK, **Responses API** (`client.responses.create`).
- Model configured via `OPENAI_MODEL` in `.env` (low-cost mini/nano).
- Only backend calls OpenAI; key stored in `.env` (gitignored).

## 6. Privacy, bias, hallucination, misuse analysis
- **Privacy:** No intentional personal-data collection. Mask phone numbers, UPI IDs, account/card numbers, OTPs, emails, USNs before sending to OpenAI and before logging. Helpline 1930 and suspicious links preserved. Users warned not to share secrets.
- **Bias:** May perform unevenly across languages/dialects or unfamiliar scam phrasing; knowledge is curated and India-UPI specific.
- **Hallucination:** Mitigated by knowledge grounding, "say so if not in knowledge", no-live-verification rule; still possible -> requires testing.
- **Misuse:** Prompt-injection resistance; refuses to write scam messages; refuses secret requests; out-of-scope refusal.

## 7. Limitations
- Cannot verify live links, numbers, accounts, transactions, or breaking news.
- Depends on quality/completeness of `data/knowledge.md`.
- LLM may still err; not legal/financial/bank authority.
- Session memory is limited to last N turns; no user authentication.

## 8. Failure cases (from real test results only)
No response-quality failures were recorded: live OpenAI tests were not run because no API key was supplied.
Offline masking tests failed twice during development (phone number over-masked as card; spaced card not masked) and were fixed.

## 9. Test summary
- Offline unit tests: 7 passed (`python -m pytest -q`).
- API smoke checks: health, empty/blank input, invalid session ID, reset, history, and root page passed.
- Live OpenAI accuracy/latency: not run (no API key supplied).
- Manual review: pending.
