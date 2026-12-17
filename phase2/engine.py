"""Offline first-order logic inference engine for ScamShield India (Phase 2)."""

from typing import Any

from phase2.kb import INITIAL_FACTS, RULES, Atom, Rule

Subst = dict[str, Any]


def is_var(term: Any) -> bool:
    """Return True if term is a logic variable (e.g., '?m')."""
    return isinstance(term, str) and term.startswith("?")


def walk(term: Any, theta: Subst) -> Any:
    """Follow variable chains in substitution theta."""
    while is_var(term) and term in theta:
        term = theta[term]
    return term


def subst_atom(atom: Atom, theta: Subst) -> Atom:
    """Apply substitution theta to all elements of an atom tuple."""
    return tuple(walk(arg, theta) for arg in atom)


def unify(a: Atom, b: Atom, theta: Subst | None = None) -> Subst | None:
    """Unify two atoms under substitution theta; return updated dict or None."""
    if theta is None:
        theta = {}
    else:
        theta = dict(theta)

    if len(a) != len(b):
        return None

    for x, y in zip(a, b):
        x = walk(x, theta)
        y = walk(y, theta)

        if x == y:
            continue
        if is_var(x):
            theta[x] = y
        elif is_var(y):
            theta[y] = x
        else:
            return None

    return theta


def _match_body(
    body: list[Atom],
    facts: set[Atom],
    theta: Subst,
) -> list[Subst]:
    """Find all substitutions theta that satisfy every atom in a rule body."""
    if not body:
        return [theta]

    first, rest = body[0], body[1:]
    results: list[Subst] = []
    first_inst = subst_atom(first, theta)

    for fact in facts:
        next_theta = unify(first_inst, fact, theta)
        if next_theta is not None:
            results.extend(_match_body(rest, facts, next_theta))

    return results


def forward_chain(
    initial_facts: set[Atom],
    rules: list[Rule],
) -> tuple[set[Atom], dict[Atom, tuple[str, list[Atom]]]]:
    """Derive all reachable facts bottom-up.

    Returns:
        derived_facts: set of all initial + inferred ground atoms
        proof_log: maps each inferred atom -> (rule_name, [supporting_body_atoms])
    """
    facts: set[Atom] = set(initial_facts)
    proof_log: dict[Atom, tuple[str, list[Atom]]] = {}

    changed = True
    while changed:
        changed = False
        for rule in rules:
            for theta in _match_body(rule.body, facts, {}):
                inferred = subst_atom(rule.head, theta)
                if inferred not in facts:
                    facts.add(inferred)
                    supporting = [subst_atom(b, theta) for b in rule.body]
                    proof_log[inferred] = (rule.name, supporting)
                    changed = True

    return facts, proof_log


def backward_chain(
    goal: Atom,
    facts: set[Atom],
    rules: list[Rule],
    theta: Subst | None = None,
    visiting: set[Atom] | None = None,
) -> list[dict[str, Any]]:
    """Prove a goal top-down; return a list of proof trees (or [] if unproven)."""
    if theta is None:
        theta = {}
    if visiting is None:
        visiting = set()

    current_goal = subst_atom(goal, theta)
    if current_goal in visiting:
        return []

    proofs: list[dict[str, Any]] = []

    # 1. Direct match against known facts
    for fact in facts:
        fact_theta = unify(current_goal, fact, theta)
        if fact_theta is not None:
            proofs.append(
                {
                    "goal": subst_atom(current_goal, fact_theta),
                    "method": "fact",
                    "bindings": fact_theta,
                    "subproofs": [],
                }
            )

    # 2. Match rule heads and recursively prove rule bodies
    next_visiting = visiting | {current_goal}
    for rule in rules:
        head_theta = unify(current_goal, rule.head, theta)
        if head_theta is None:
            continue

        branch_states: list[tuple[Subst, list[dict[str, Any]]]] = [(head_theta, [])]
        for body_atom in rule.body:
            expanded: list[tuple[Subst, list[dict[str, Any]]]] = []
            for cur_theta, sub_trees in branch_states:
                for sub_proof in backward_chain(
                    body_atom, facts, rules, cur_theta, next_visiting
                ):
                    merged_theta = {**cur_theta, **sub_proof["bindings"]}
                    expanded.append((merged_theta, sub_trees + [sub_proof]))
            branch_states = expanded

        for final_theta, sub_trees in branch_states:
            proofs.append(
                {
                    "goal": subst_atom(rule.head, final_theta),
                    "rule": rule.name,
                    "method": "rule",
                    "bindings": final_theta,
                    "subproofs": sub_trees,
                }
            )

    return proofs


def explain_why(atom: Atom, proof_log: dict[Atom, tuple[str, list[Atom]]]) -> str:
    """Format a human-readable 'Why?' trace from forward_chain's proof_log."""
    if atom not in proof_log:
        return f"'{atom}' is an initial fact or was not derived by any rule."
    rule_name, premises = proof_log[atom]
    premise_str = ", ".join(str(p) for p in premises)
    return f"'{atom}' was inferred by {rule_name} from: {premise_str}."


def format_proof(proof: dict[str, Any], indent: int = 0) -> str:
    """Render a backward_chain proof dictionary as an indented tree string."""
    pad = "  " * indent
    goal = proof["goal"]
    if proof["method"] == "fact":
        line = f"{pad}- FACT {goal} [bindings={proof['bindings']}]"
    else:
        line = (
            f"{pad}- RULE {proof['rule']} -> {goal} "
            f"[bindings={proof['bindings']}]"
        )
    children = [format_proof(sub, indent + 1) for sub in proof.get("subproofs", [])]
    return "\n".join([line, *children])


def why_chain(
    target: Atom,
    proof_log: dict[Atom, tuple[str, list[Atom]]],
    initial_facts: set[Atom],
    seen: set[Atom] | None = None,
) -> list[str]:
    """Recursively collect step-by-step 'Why?' lines down to initial facts."""
    if seen is None:
        seen = set()
    if target in seen:
        return []
    seen.add(target)

    if target in initial_facts:
        return [f"Given fact: {target}"]
    if target not in proof_log:
        return [f"Not derived from initial facts: {target}"]

    rule_name, premises = proof_log[target]
    lines = [
        f"{target} because {rule_name} applies to: {', '.join(str(p) for p in premises)}"
    ]
    for prem in premises:
        lines.extend(why_chain(prem, proof_log, initial_facts, seen))
    return lines


if __name__ == "__main__":
    test_facts: set[Atom] = set(INITIAL_FACTS) | {
        ("claims_bank_or_authority", "msg2"),
        ("threatens_account_block", "msg2"),
    }
    derived, log = forward_chain(test_facts, RULES)

    print("=== WHY TRACE (msg1) ===")
    for step in why_chain(
        ("critical_scam_do_not_pay_or_click", "msg1"), log, test_facts
    ):
        print(" ", step)

    queries: list[Atom] = [
        ("critical_scam_do_not_pay_or_click", "msg1"),
        ("impersonation_scam", "msg2"),
        ("urgent_1930_and_bank_action", "msg1"),
    ]

    print("\n=== BACKWARD CHAINING QUERIES ===")
    for q in queries:
        proofs = backward_chain(q, test_facts, RULES)
        verdict = "YES" if proofs else "NO"
        print(f"Query {q} -> {verdict} ({len(proofs)} proof(s))")
        for pr in proofs:
            print(format_proof(pr, indent=1))


def text_to_facts(message: str, msg_id: str = "msg_user") -> set[Atom]:
    """Extract candidate FOL facts for msg_id from user text."""
    low = message.lower()
    facts: set[Atom] = set()

    if any(k in low for k in ("upi pin", "pin to receive", "qr", "collect")):
        facts.add(("asks_pin_or_qr_to_receive", msg_id))
    if any(k in low for k in ("urgent", "immediately", "within", "reward", "cashback", "lottery", "won")):
        facts.add(("creates_urgency_or_reward", msg_id))
    if "http://" in low or "https://" in low or any(k in low for k in ("link", "click", "apk", "anydesk", "teamviewer", "screen")):
        facts.add(("has_link_or_app_or_screen_ask", msg_id))
    if any(k in low for k in ("bank", "rbi", "police", "cyber", "kyc", "authority")):
        facts.add(("claims_bank_or_authority", msg_id))
    if any(k in low for k in ("block", "blocked", "suspend", "suspended", "freeze")):
        facts.add(("threatens_account_block", msg_id))
    if any(k in low for k in ("lost money", "debited", "sent money", "paid", "shared pin", "shared otp", "otp")):
        facts.add(("money_lost_or_secret_shared", msg_id))

    return facts


def respond_to_message(
    message: str,
    facts: set[Atom] | None = None,
    msg_id: str = "msg_user",
    last_goal: Atom = ("critical_scam_do_not_pay_or_click", "msg_user"),
) -> tuple[str, set[Atom], Atom]:
    """Connect detect_intent() with forward/backward chaining, 'Why?', and follow-ups."""
    from phase2.intents import detect_intent

    current_facts = set(INITIAL_FACTS) if facts is None else set(facts)
    intent = detect_intent(message)
    active_goal: Atom = (last_goal[0], msg_id)

    if intent == "greeting":
        return (
            "Hello! Share a suspicious message to check it with ScamShield's logic engine, or ask how to report fraud.",
            current_facts,
            active_goal,
        )

    if intent == "out_of_scope":
        return (
            "Out of scope: I only assist with scam checks, safety guidance, and cybercrime reporting (1930 in India).",
            current_facts,
            active_goal,
        )

    if intent == "report_scam":
        return (
            "To report fraud in India, call helpline 1930 immediately, file on cybercrime.gov.in, and contact your bank to freeze/dispute the transaction.",
            current_facts,
            active_goal,
        )

    if intent == "money_lost":
        current_facts.add(("money_lost_or_secret_shared", msg_id))
        active_goal = ("urgent_1930_and_bank_action", msg_id)

    current_facts |= text_to_facts(message, msg_id=msg_id)
    derived, log = forward_chain(current_facts, RULES)

    if intent == "why":
        steps = why_chain(active_goal, log, current_facts)
        return ("Why trace:\n" + "\n".join(f"  - {s}" for s in steps)), current_facts, active_goal

    if ("claims_bank_or_authority", msg_id) in current_facts and ("threatens_account_block", msg_id) in current_facts:
        active_goal = ("impersonation_scam", msg_id)
    elif intent != "money_lost":
        active_goal = ("critical_scam_do_not_pay_or_click", msg_id)

    proofs = backward_chain(active_goal, current_facts, RULES)
    verdict = "YES" if proofs else "NO"
    out: list[str] = [
        f"Intent: {intent}",
        f"Goal {active_goal} -> {verdict} ({len(proofs)} proof(s))",
    ]
    if proofs:
        out.append("Why? explanation:")
        for step in why_chain(active_goal, log, current_facts):
            out.append(f"  - {step}")

    post_goal: Atom = ("urgent_1930_and_bank_action", msg_id)
    post_proofs = backward_chain(post_goal, current_facts, RULES)
    if not post_proofs and ("money_lost_or_secret_shared", msg_id) not in current_facts:
        out.append(
            f"Follow-up: Goal {post_goal} is currently NO (0 proofs). Did you lose money or share a PIN/OTP/secret? (You can also type 'why'.)"
        )
    elif post_proofs:
        out.append(f"Post-fraud goal {post_goal} -> YES: Call 1930 and alert your bank immediately.")

    return "\n".join(out), current_facts, active_goal
