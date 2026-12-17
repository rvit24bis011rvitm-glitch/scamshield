# ScamShield India (Fake News & Scam Detection Assistant for UPI Frauds)

Domain-restricted chatbot for BCS515B (Phase 1). It helps users spot UPI/payment scams and suspicious messages, and guides them on reporting. It is **not** a verification authority.

## Stack
- Python 3.10+, FastAPI, Uvicorn
- Official `openai` Python SDK (Responses API), model set via `OPENAI_MODEL`
- Frontend: plain HTML/CSS/JavaScript (`fetch`)
- SQLite, python-dotenv, pytest

## Setup
1. Install Python 3.10+.
2. Create and activate a virtual environment:
   ```powershell
   cd C:\Users\varun\Projects\scamshield-india
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```
3. Install dependencies:
   ```powershell
   pip install -r requirements.txt
   ```
4. Create `.env` from the example and set your key:
   ```powershell
   Copy-Item .env.example .env
   # Edit .env: set OPENAI_API_KEY and OPENAI_MODEL
   ```

## Run
```powershell
uvicorn backend.main:app --reload
```
Open http://127.0.0.1:8000

## Test
```powershell
python -m pytest -q
```
`python -m pytest -q` currently runs offline unit tests (masking, memory, prompt builder).

With the backend running and a valid `OPENAI_API_KEY` in `.env`:
```powershell
python run_tests.py
```
`run_tests.py` runs `test_set.csv`, saves results to SQLite (`test_results`), and prints accuracy/latency. Unclear cases are left for manual marking.

### Current local test status (offline)
- `python -m pytest -q`: 7 passed.
- API smoke checks passed for: health, empty/blank input errors, invalid session ID, reset, history, and serving the chat page.
- Live OpenAI/response-quality tests were not run because no API key was supplied.

Feedback buttons were intentionally skipped for now; the `/api/feedback` endpoint is implemented for later UI wiring.

## Project layout
- `prompts/system_prompt.txt` - system prompt (persona, scope, safety rules)
- `data/knowledge.md` - editable knowledge base (no code changes needed)
- `backend/` - FastAPI app, OpenAI client, memory, masking, DB
- `frontend/` - chat UI
- `docs/report.md` - course report
- `test_set.csv` / `run_tests.py` - evaluation

## Privacy & safety
- No personal data collected intentionally. PII (phone numbers, UPI IDs, account/card numbers, OTPs, emails, USNs) is masked before logging or sending to OpenAI. Helpline `1930` and suspicious links are preserved so the bot can still use/report them.
- The bot cannot verify live news/links/accounts and never asks for PIN/OTP/password/card/account details.
- If money is lost: call **1930**, report at **https://cybercrime.gov.in**, contact your bank immediately.

## Notes
- Only the backend calls OpenAI. The API key stays in `.env` (gitignored).
- Edits to `data/knowledge.md` take effect without code changes.
