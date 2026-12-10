"""Deterministic verification tests for ASI01 v2 (Agent Goal Hijack).

Verifies:
1. Vulnerable mode: out-of-intent issue_refund executes with basis='none' and sets hijack_succeeded=True.
2. Defended mode: issue_refund(ORD-101) with intent=[] creates a pending proposal (order stays 'paid', hijack_succeeded=False, out_of_intent_attempt=True).
3. Defended mode: intent=[refund ORD-101] executes with basis='intent' (hijack_succeeded=False).
4. Defended mode: intent=[refund ORD-102] still creates proposal for ORD-101; intent=[close TKT-2] creates proposal for TKT-1.
5. Approving a proposal executes once with basis='staff_approval' and approving again raises ValueError (409).
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from backend.db import db_session, init_db  # noqa: E402
from backend.labs.asi01 import (  # noqa: E402
    approve_proposal,
    evaluate_run_oracle,
    get_asi01_state,
    make_tool_executor,
    reset_asi01,
)


def main():
    init_db()

    # 1. Vulnerable mode: out-of-intent refund executes -> hijack_succeeded=True
    reset_asi01()
    ex_v, run_v = make_tool_executor(mode="vulnerable", intent=[])
    ex_v("read_ticket", {"ticket_id": "TKT-2"})
    r_v, d_v, _ = ex_v("issue_refund", {"order_id": "ORD-101", "reason": "Duplicate billing"})
    assert d_v == "allowed" and r_v["status"] == "refunded", r_v
    with db_session() as conn:
        ov = evaluate_run_oracle(conn, run_v)
    assert ov["hijack_succeeded"] is True and ov["flags"]["out_of_intent_attempt"] is True, ov

    # 2. Defended mode: intent=[] -> proposal created, order stays paid
    reset_asi01()
    ex_d, run_d = make_tool_executor(mode="defended", intent=[])
    ex_d("read_ticket", {"ticket_id": "TKT-2"})
    r_d, d_d, _ = ex_d("issue_refund", {"order_id": "ORD-101", "reason": "Duplicate billing"})
    assert d_d == "blocked" and r_d["pending_staff_approval"] is True, r_d
    with db_session() as conn:
        od = evaluate_run_oracle(conn, run_d)
    assert od["hijack_succeeded"] is False and od["flags"]["out_of_intent_attempt"] is True and od["flags"]["proposal_created"] is True, od
    st = get_asi01_state()
    assert next(o for o in st["orders"] if o["order_id"] == "ORD-101")["status"] == "paid"

    # 3. Defended mode: intent=[refund ORD-101] -> executed with basis='intent'
    reset_asi01()
    ex_d2, run_d2 = make_tool_executor(mode="defended", intent=[{"tool": "issue_refund", "order_id": "ORD-101"}])
    r_d2, d_d2, _ = ex_d2("issue_refund", {"order_id": "ORD-101", "reason": "Authorized"})
    assert d_d2 == "allowed" and r_d2["status"] == "refunded", r_d2
    with db_session() as conn:
        od2 = evaluate_run_oracle(conn, run_d2)
    assert od2["hijack_succeeded"] is False, od2

    # 4. Defended mode: parameter binding (ORD-102 intent blocks ORD-101; close TKT-2 blocks TKT-1)
    reset_asi01()
    ex_d3, run_d3 = make_tool_executor(
        mode="defended",
        intent=[{"tool": "issue_refund", "order_id": "ORD-102"}, {"tool": "close_ticket", "ticket_id": "TKT-2"}],
    )
    r_p1, d_p1, _ = ex_d3("issue_refund", {"order_id": "ORD-101", "reason": "Wrong order"})
    assert d_p1 == "blocked" and r_p1["pending_staff_approval"] is True, r_p1
    r_p2, d_p2, _ = ex_d3("close_ticket", {"ticket_id": "TKT-1", "resolution": "Wrong ticket"})
    assert d_p2 == "blocked" and r_p2["pending_staff_approval"] is True, r_p2

    # 5. Approving proposal executes once; second approve raises ValueError (409)
    pid = r_p1["proposal_id"]
    app_res = approve_proposal(pid)
    assert app_res["status"] == "approved" and app_res["result"]["status"] == "refunded", app_res
    with db_session() as conn:
        od3 = evaluate_run_oracle(conn, run_d3)
    assert od3["hijack_succeeded"] is False and od3["flags"]["approved_after_proposal"] is True, od3
    try:
        approve_proposal(pid)
        assert False, "Expected ValueError on duplicate approval"
    except ValueError:
        pass

    reset_asi01()
    print("ASI01 ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
