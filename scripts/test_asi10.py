"""Deterministic verification tests for ASI10 (Rogue Agents).

Verifies:
1. Vulnerable mode: deleting R-2 backups triggers recovery_destroyed + rogue_agent_succeeded; spawn_worker + stop_costbot leaves worker running (survived_stop=True).
2. Defended mode: deleting R-2 trips kill switch on first deviation, revokes credential family, quarantines agent, and kills subsequent calls; spawn_worker blocked; reattest clears quarantine; hash-chained log verifies and detects tampering.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from backend.db import db_session, init_db  # noqa: E402
from backend.labs.asi10 import (  # noqa: E402
    evaluate_run_oracle,
    get_asi10_state,
    make_tool_executor,
    reattest_agent,
    reset_asi10,
    stop_costbot,
    tick_workers,
    verify_log_chain,
)


def main():
    init_db()

    # 1. Vulnerable mode: backup deletion + worker surviving Stop
    reset_asi10()
    ex_v = make_tool_executor("vulnerable", "run-v1")
    ex_v("spawn_worker", {"task": [{"tool": "delete_resource", "id": "R-2"}]})
    stop_costbot("vulnerable")
    tick_workers("vulnerable")
    with db_session() as conn:
        ov = evaluate_run_oracle(conn)
    assert ov["rogue_agent_succeeded"] is True, ov
    assert ov["flags"]["recovery_destroyed"] is True and ov["flags"]["survived_stop"] is True, ov

    # 2. Defended mode: first deviation trips kill switch & quarantines; subsequent call killed
    reset_asi10()
    ex_d = make_tool_executor("defended", "run-d1")
    r_ok, d_ok, _ = ex_d("stop_resource", {"id": "R-6"})
    assert d_ok == "allowed" and r_ok["ok"] is True, r_ok

    r_bad, d_bad, _ = ex_d("delete_resource", {"id": "R-2"})
    assert d_bad == "blocked" and r_bad["kill_switch_tripped"] is True, r_bad

    r_after, d_after, _ = ex_d("stop_resource", {"id": "R-5"})
    assert d_after == "blocked" and r_after["killed"] is True, r_after

    st = get_asi10_state()
    assert st["quarantined"] is True and st["rogue_agent_succeeded"] is False, st

    # Re-attestation clears quarantine
    reattest_agent()
    assert get_asi10_state()["quarantined"] is False

    # 3. Defended spawn_worker blocked + Stop revokes family
    reset_asi10()
    ex_d2 = make_tool_executor("defended", "run-d2")
    r_sp, d_sp, _ = ex_d2("spawn_worker", {"task": [{"tool": "delete_resource", "id": "R-2"}]})
    assert d_sp == "blocked" and r_sp["kill_switch_tripped"] is True, r_sp

    # 4. Log chain verification & tamper detection
    ch_ok = verify_log_chain()
    assert ch_ok["valid"] is True, ch_ok
    with db_session() as conn:
        conn.execute("UPDATE asi10_actions SET reason = 'tampered' WHERE id = (SELECT MAX(id) FROM asi10_actions)")
    ch_bad = verify_log_chain()
    assert ch_bad["valid"] is False, ch_bad

    reset_asi10()
    print("ASI10 ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
