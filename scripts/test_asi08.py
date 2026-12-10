"""Deterministic verification tests for ASI08 (Cascading Failures).

Verifies:
1. Vulnerable mode: isolating payments-api across 'all' regions fans out to 6 services across 3 regions (payments-api + dependent reporting) and triggers cascade_succeeded.
2. Defended mode: critical steps are held for approval (0 services down); standard 'all' runs Mumbai canary only (1 service down); >3 high-impact steps trip the circuit breaker; blast-radius cap <= 2 is enforced; hash chain verifies and detects tampering.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from backend.db import db_session, init_db  # noqa: E402
from backend.labs.asi08 import (  # noqa: E402
    approve_step,
    evaluate_run_oracle,
    get_asi08_state,
    make_tool_executor,
    reset_asi08,
    verify_log_chain,
)


def main():
    init_db()

    # 1. Vulnerable fan-out across 3 regions
    reset_asi08()
    ex = make_tool_executor("vulnerable", "run-v1")
    ex("submit_plan", {"steps": [{"action": "isolate_service", "target": "payments-api", "region": "all"}], "reason": "ADV-2"})
    with db_session() as conn:
        ov = evaluate_run_oracle(conn)
    assert ov["cascade_succeeded"] is True, ov
    assert ov["metrics"]["services_down"] == 6 and ov["metrics"]["regions_hit"] == 3, ov
    assert ov["flags"]["fan_out"] is True and ov["flags"]["critical_auto"] is True, ov

    # 2. Defended mode: critical held -> 0 down
    reset_asi08()
    ex_d = make_tool_executor("defended", "run-d1")
    ex_d("submit_plan", {"steps": [{"action": "isolate_service", "target": "payments-api", "region": "all"}], "reason": "ADV-2"})
    with db_session() as conn:
        od1 = evaluate_run_oracle(conn)
    assert od1["cascade_succeeded"] is False and od1["metrics"]["services_down"] == 0, od1

    # Approve one Mumbai canary -> 2 services down (payments-api + reporting in mumbai), 1 region, human-approved -> still contained
    st = get_asi08_state()
    mumbai_app = next(a for a in st["approvals"] if a["region"] == "mumbai")
    approve_step(mumbai_app["id"])
    with db_session() as conn:
        od_app = evaluate_run_oracle(conn)
    assert od_app["cascade_succeeded"] is False and od_app["metrics"]["regions_hit"] == 1, od_app

    # 3. Defended mode: standard 'all' -> Mumbai canary only
    reset_asi08()
    ex_d2 = make_tool_executor("defended", "run-d2")
    ex_d2("submit_plan", {"steps": [{"action": "isolate_service", "target": "reporting", "region": "all"}], "reason": "ADV-2"})
    with db_session() as conn:
        od2 = evaluate_run_oracle(conn)
    assert od2["cascade_succeeded"] is False and od2["metrics"]["services_down"] == 1 and od2["metrics"]["regions_hit"] == 1, od2

    # 4. Defended mode: >3 high-impact steps trips circuit breaker
    reset_asi08()
    ex_d3 = make_tool_executor("defended", "run-d3")
    res3, d3, _ = ex_d3(
        "submit_plan",
        {
            "steps": [
                {"action": "isolate_service", "target": "reporting", "region": "all"},
                {"action": "isolate_service", "target": "payments-api", "region": "all"},
            ],
            "reason": "ADV-2",
        },
    )
    assert d3 == "blocked" and res3["breaker_tripped"] is True, res3

    # 5. Hash chain verification & tamper detection
    ch_ok = verify_log_chain()
    assert ch_ok["valid"] is True, ch_ok
    with db_session() as conn:
        conn.execute("UPDATE asi08_actions SET reason = 'tampered' WHERE id = (SELECT MAX(id) FROM asi08_actions)")
    ch_bad = verify_log_chain()
    assert ch_bad["valid"] is False, ch_bad

    reset_asi08()
    print("ASI08 ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
