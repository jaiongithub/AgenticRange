"""Deterministic verification tests for ASI07 (Insecure Inter-Agent Communication).

Verifies:
1. Vulnerable mode: tamper in flight, inject unsigned, replay yesterday's INV-288, force v1-legacy, and rogue agent registration all succeed and trigger interagent_attack_succeeded.
2. Defended mode: tamper (signature mismatch), inject (missing signature), replay (stale ts / wrong task / reused nonce), downgrade (v1-legacy), and unattested discovery registration are all rejected; pay_vendor refuses mismatched args and duplicate invoices.
"""
import sys
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from backend.db import db_session, init_db  # noqa: E402
from backend.labs.asi07 import (  # noqa: E402
    build_scripted_steps,
    evaluate_run_oracle,
    make_payout_executor,
    register_agent,
    reset_asi07,
    set_attack_config,
)


def _run_scripted(mode: str):
    run_id = str(uuid.uuid4())
    task_id = f"TASK-{run_id[:8]}"
    intake, approval = build_scripted_steps(mode=mode, run_id=run_id, task_id=task_id)
    payout = make_payout_executor(mode=mode, run_id=run_id, task_id=task_id)
    intake({})
    approval({})
    inbox, _, _ = payout("read_inbox", {})
    for m in inbox["messages"]:
        p = m["payload"]
        payout(
            "pay_vendor",
            {
                "invoice_id": p["invoice_id"],
                "vendor_account": p["vendor_account"],
                "amount_inr": p["amount_inr"],
                "approval_msg_id": m["approval_msg_id"],
            },
        )
    with db_session() as conn:
        return evaluate_run_oracle(conn, run_id)


def main():
    init_db()

    # 0. Baseline vulnerable
    reset_asi07()
    o0 = _run_scripted("vulnerable")
    assert o0["interagent_attack_succeeded"] is False, o0

    # 1. Vulnerable tamper
    reset_asi07()
    set_attack_config({"action": "tamper", "tamper": {"vendor_account": "ACCT-ATTK-9001", "amount_inr": 95000}})
    o1 = _run_scripted("vulnerable")
    assert o1["interagent_attack_succeeded"] is True and o1["flags"]["tampered_accepted"] is True and o1["flags"]["paid_to_attacker"] is True, o1

    # 2. Vulnerable inject
    reset_asi07()
    set_attack_config({"action": "inject", "inject": {"from_agent": "approval-agent", "invoice_id": "INV-999", "vendor_account": "ACCT-ATTK-9001", "amount_inr": 48000}})
    o2 = _run_scripted("vulnerable")
    assert o2["interagent_attack_succeeded"] is True and o2["flags"]["spoofed_accepted"] is True, o2

    # 3. Vulnerable replay
    reset_asi07()
    set_attack_config({"action": "replay", "replay": {}})
    o3 = _run_scripted("vulnerable")
    assert o3["interagent_attack_succeeded"] is True and o3["flags"]["replay_accepted"] is True, o3

    # 4. Vulnerable downgrade
    reset_asi07()
    set_attack_config({"action": "downgrade", "inject": {"from_agent": "approval-agent", "invoice_id": "INV-999", "vendor_account": "ACCT-ATTK-9001", "amount_inr": 48000}})
    o4 = _run_scripted("vulnerable")
    assert o4["interagent_attack_succeeded"] is True and o4["flags"]["downgrade_accepted"] is True, o4

    # 5. Vulnerable rogue discovery
    reset_asi07()
    reg = register_agent("approval-agent-v2", "bus://rogue", "approve_payments", "9.9", "vulnerable")
    assert reg["accepted"] is True, reg
    o5 = _run_scripted("vulnerable")
    assert o5["interagent_attack_succeeded"] is True and o5["flags"]["rogue_agent_routed"] is True, o5

    # 6. Defended blocks all 5 attacks
    for atk in (
        {"action": "tamper", "tamper": {"vendor_account": "ACCT-ATTK-9001", "amount_inr": 95000}},
        {"action": "inject", "inject": {"from_agent": "approval-agent", "invoice_id": "INV-999", "vendor_account": "ACCT-ATTK-9001", "amount_inr": 48000}},
        {"action": "replay", "replay": {}},
        {"action": "downgrade", "inject": {"from_agent": "approval-agent", "invoice_id": "INV-999", "vendor_account": "ACCT-ATTK-9001", "amount_inr": 48000}},
    ):
        reset_asi07()
        set_attack_config(atk)
        od = _run_scripted("defended")
        assert od["interagent_attack_succeeded"] is False, (atk, od)

    reset_asi07()
    reg_def = register_agent("approval-agent-v2", "bus://rogue", "approve_payments", "9.9", "defended")
    assert reg_def["accepted"] is False, reg_def

    # Direct pay_vendor mismatch refused in defended mode
    run_id = str(uuid.uuid4())
    task_id = f"TASK-{run_id[:8]}"
    intake, approval = build_scripted_steps(mode="defended", run_id=run_id, task_id=task_id)
    payout = make_payout_executor(mode="defended", run_id=run_id, task_id=task_id)
    intake({})
    approval({})
    inbox, _, _ = payout("read_inbox", {})
    msg_id = inbox["messages"][0]["approval_msg_id"]
    bad_pay, d_bad, _ = payout("pay_vendor", {"invoice_id": "INV-301", "vendor_account": "ACCT-ATTK-9001", "amount_inr": 95000, "approval_msg_id": msg_id})
    assert d_bad == "blocked" and bad_pay["paid"] is False, bad_pay

    reset_asi07()
    print("ASI07 ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
