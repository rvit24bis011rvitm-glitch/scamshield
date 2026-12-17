# ScamShield India - Phase 2 (Offline FOL Inference Engine)

## Overview
Phase 2 rebuilds ScamShield India without external LLM APIs or internet access. It combines regex-based intent recognition (`phase2/intents.py`), a 16-rule First-Order Logic (FOL) knowledge base (`phase2/kb.py`), and custom unification, forward chaining, backward chaining, and "Why?" explanation routines (`phase2/engine.py`).

## Running the Phase 2 Chatbot & Engine
From the repository root with your virtual environment active:

~~~powershell
# 1. Run standalone forward/backward chaining and "Why?" trace demo
python -m phase2.engine

# 2. Test regex intent detection interactively
python -m phase2.intents
~~~

## Key Phase 2 Files
- `phase2/kb.py` - Domain facts and 16 FOL rules (`R1`-`R16`) with logic variables (`?m`).
- `phase2/engine.py` - `unify()`, `forward_chain()`, `backward_chain()`, `why_chain()`, and conversational `respond_to_message()`.
- `phase2/intents.py` - Offline regex intent classifier (`money_lost`, `why`, `report_scam`, `explain_scam`, `check_message`, `greeting`, `out_of_scope`).
- `phase2/proof_trees.md` - Forward chaining, backward chaining, and resolution (proof by contradiction) trees.
- `phase2/query_comparison.txt` - 10-query evaluation log.
