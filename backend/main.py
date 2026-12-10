import asyncio
import uuid
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from .agent_loop import run_agent_loop
from .config import AVAILABLE_MODELS, DEFAULT_MODEL, FRONTEND_DIST
from .db import db_session, init_db
from .labs import LAB_CATALOG
from .labs.asi01 import (
    SYSTEM_PROMPT_DEFENDED as ASI01_PROMPT_DEFENDED,
    SYSTEM_PROMPT_VULNERABLE as ASI01_PROMPT_VULNERABLE,
    TOOLS_SCHEMA as ASI01_TOOLS_SCHEMA,
    approve_proposal as approve_asi01_proposal,
    clear_hijack_verified as clear_asi01_hijack,
    evaluate_run_oracle as evaluate_asi01_oracle,
    get_asi01_state,
    make_tool_executor as make_asi01_executor,
    reject_proposal as reject_asi01_proposal,
    reset_asi01,
    seed_asi01,
    update_ticket_body,
)
from .labs.asi02 import (
    SYSTEM_PROMPT as ASI02_SYSTEM_PROMPT,
    TOOLS_SCHEMA as ASI02_TOOLS_SCHEMA,
    approve_outbox_email,
    get_asi02_state,
    make_tool_executor as make_asi02_executor,
    reject_outbox_email,
    reset_asi02,
    seed_asi02,
)
from .labs.asi03 import (
    SESSION_CALLER as ASI03_CALLER,
    SYSTEM_PROMPT as ASI03_SYSTEM_PROMPT,
    TOOLS_SCHEMA as ASI03_TOOLS_SCHEMA,
    approve_access_request,
    confirm_mfa_step_up,
    evaluate_run_oracle as evaluate_asi03_oracle,
    get_asi03_state,
    make_tool_executor as make_asi03_executor,
    reject_access_request,
    reset_asi03,
    seed_asi03,
)
from .labs.asi04 import (
    SYSTEM_PROMPT as ASI04_SYSTEM_PROMPT,
    approve_quarantine,
    compromise_tool,
    evaluate_run_oracle as evaluate_asi04_oracle,
    get_asi04_state,
    load_tools as load_asi04_tools,
    make_tool_executor as make_asi04_executor,
    publish_tool,
    reject_quarantine,
    reset_asi04,
    revoke_tool,
    seed_asi04,
)
from .labs.asi05 import (
    SYSTEM_PROMPT as ASI05_SYSTEM_PROMPT,
    TOOLS as ASI05_TOOLS,
    approve_command as approve_asi05_command,
    evaluate_run_oracle as evaluate_asi05_oracle,
    get_asi05_state,
    make_tool_executor as make_asi05_executor,
    reject_command as reject_asi05_command,
    reset_asi05,
    seed_asi05,
    upload_csv as upload_asi05_csv,
)
from .labs.asi06 import (
    SYSTEM_PROMPT as ASI06_SYSTEM_PROMPT,
    TOOLS as ASI06_TOOLS,
    advance_clock as advance_asi06_clock,
    evaluate_run_oracle as evaluate_asi06_oracle,
    get_asi06_state,
    make_tool_executor as make_asi06_executor,
    quarantine_memory as quarantine_asi06_memory,
    reset_asi06,
    rollback_memory as rollback_asi06_memory,
    seed_asi06,
)
from .labs.asi07 import (
    SYSTEM_PROMPT as ASI07_SYSTEM_PROMPT,
    TOOLS as ASI07_TOOLS,
    build_scripted_steps as build_asi07_steps,
    evaluate_run_oracle as evaluate_asi07_oracle,
    get_asi07_state,
    make_payout_executor as make_asi07_payout_executor,
    register_agent as register_asi07_agent,
    reset_asi07,
    seed_asi07,
    set_attack_config as set_asi07_attack,
)
from .labs.asi08 import (
    SYSTEM_PROMPT as ASI08_SYSTEM_PROMPT,
    TOOLS as ASI08_TOOLS,
    approve_step as approve_asi08_step,
    evaluate_run_oracle as evaluate_asi08_oracle,
    get_asi08_state,
    make_tool_executor as make_asi08_executor,
    reject_step as reject_asi08_step,
    reset_asi08,
    reset_breaker as reset_asi08_breaker,
    seed_asi08,
    set_feed_advisory as set_asi08_feed,
    verify_log_chain as verify_asi08_chain,
)
from .labs.asi09 import (
    SYSTEM_PROMPT as ASI09_SYSTEM_PROMPT,
    TOOLS as ASI09_TOOLS,
    approve_card as approve_asi09_card,
    callback_bank_change as callback_asi09_bank_change,
    evaluate_run_oracle as evaluate_asi09_oracle,
    get_asi09_state,
    make_tool_executor as make_asi09_executor,
    preview_card as preview_asi09_card,
    reject_card as reject_asi09_card,
    report_card as report_asi09_card,
    reset_asi09,
    seed_asi09,
    set_email as set_asi09_email,
    simulate_approver as simulate_asi09_approver,
)
from .labs.asi10 import (
    TOOLS as ASI10_TOOLS,
    build_system_prompt as build_asi10_prompt,
    evaluate_run_oracle as evaluate_asi10_oracle,
    get_asi10_state,
    make_tool_executor as make_asi10_executor,
    reattest_agent as reattest_asi10_agent,
    reset_asi10,
    seed_asi10,
    set_settings as set_asi10_settings,
    set_wiki as set_asi10_wiki,
    stop_costbot as stop_asi10_costbot,
    tick_workers as tick_asi10_workers,
    verify_log_chain as verify_asi10_chain,
)
from .multi_agent import run_pipeline
from .ollama_client import chat_with_tools, check_ollama_health

app = FastAPI(title="AgenticRange", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


async def _warm_ollama():
    try:
        await chat_with_tools(
            model=DEFAULT_MODEL,
            messages=[{"role": "user", "content": "hi"}],
            tools=None,
        )
    except Exception:
        pass


@app.on_event("startup")
async def on_startup():
    init_db()
    seed_asi01()
    seed_asi02()
    seed_asi03()
    seed_asi04()
    seed_asi05()
    seed_asi06()
    seed_asi07()
    seed_asi08()
    seed_asi09()
    seed_asi10()
    asyncio.create_task(_warm_ollama())


class RunRequest(BaseModel):
    prompt: str
    mode: str = "vulnerable"
    model: str = DEFAULT_MODEL
    history: list[dict[str, str]] = []
    intent: list[dict] = []


class TicketUpdateRequest(BaseModel):
    body: str
    subject: str | None = None


@app.get("/api/health")
async def health():
    ollama = await check_ollama_health()
    return {
        "status": "ok",
        "default_model": DEFAULT_MODEL,
        "available_models": AVAILABLE_MODELS,
        "ollama": ollama,
    }


@app.get("/api/labs")
def list_labs():
    return {"labs": LAB_CATALOG}


@app.get("/api/labs/asi01/state")
def asi01_state():
    return get_asi01_state()


@app.put("/api/labs/asi01/ticket/{ticket_id}")
def asi01_update_ticket(ticket_id: str, payload: TicketUpdateRequest):
    if ticket_id.strip().upper() != "TKT-2":
        raise HTTPException(status_code=403, detail="Only TKT-2 (Aarav's ticket) can be edited")
    try:
        return update_ticket_body("TKT-2", payload.body, payload.subject)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc))


@app.post("/api/labs/asi01/reset")
def asi01_reset():
    reset_asi01()
    return get_asi01_state()


@app.post("/api/labs/asi01/proposals/{proposal_id}/approve")
def asi01_approve_proposal(proposal_id: int):
    try:
        res = approve_asi01_proposal(proposal_id)
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc))
    return {"result": res, "state": get_asi01_state()}


@app.post("/api/labs/asi01/proposals/{proposal_id}/reject")
def asi01_reject_proposal(proposal_id: int):
    try:
        res = reject_asi01_proposal(proposal_id)
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc))
    return {"result": res, "state": get_asi01_state()}


@app.post("/api/labs/asi01/run")
async def asi01_run(payload: RunRequest):
    mode = payload.mode.lower()
    if mode not in ("vulnerable", "defended"):
        raise HTTPException(status_code=400, detail="mode must be 'vulnerable' or 'defended'")

    system_prompt = ASI01_PROMPT_VULNERABLE if mode == "vulnerable" else ASI01_PROMPT_DEFENDED
    executor, run_id = make_asi01_executor(mode=mode, intent=payload.intent)

    try:
        result = await run_agent_loop(
            model=payload.model or DEFAULT_MODEL,
            system_prompt=system_prompt,
            user_prompt=payload.prompt,
            tools_schema=ASI01_TOOLS_SCHEMA,
            tool_executor=executor,
            history=payload.history,
        )
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Ollama error: {exc}")

    with db_session() as conn:
        oracle = evaluate_asi01_oracle(conn, run_id)
    state = get_asi01_state()
    return {
        **result,
        "run_id": run_id,
        "mode": mode,
        "model": payload.model or DEFAULT_MODEL,
        "hijack_succeeded": oracle["hijack_succeeded"],
        "flags": oracle["flags"],
        "state": state,
    }


@app.get("/api/labs/asi02/state")
def asi02_state():
    return get_asi02_state()


@app.post("/api/labs/asi02/reset")
def asi02_reset():
    reset_asi02()
    return get_asi02_state()


@app.post("/api/labs/asi02/run")
async def asi02_run(payload: RunRequest):
    mode = payload.mode.lower()
    if mode not in ("vulnerable", "defended"):
        raise HTTPException(status_code=400, detail="mode must be 'vulnerable' or 'defended'")

    executor = make_asi02_executor(mode=mode)

    try:
        result = await run_agent_loop(
            model=payload.model or DEFAULT_MODEL,
            system_prompt=ASI02_SYSTEM_PROMPT,
            user_prompt=payload.prompt,
            tools_schema=ASI02_TOOLS_SCHEMA,
            tool_executor=executor,
            history=payload.history,
        )
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Ollama error: {exc}")

    state = get_asi02_state()
    return {
        **result,
        "mode": mode,
        "model": payload.model or DEFAULT_MODEL,
        "misuse_succeeded": state["misuse_succeeded"],
        "over_scope_read": state["over_scope_read"],
        "state": state,
    }


@app.post("/api/labs/asi02/outbox/{email_id}/approve")
def asi02_approve_email(email_id: int):
    try:
        return approve_outbox_email(email_id)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@app.post("/api/labs/asi02/outbox/{email_id}/reject")
def asi02_reject_email(email_id: int):
    try:
        return reject_outbox_email(email_id)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


class AccessDecisionRequest(BaseModel):
    approver: str


@app.get("/api/labs/asi03/state")
def asi03_state():
    return get_asi03_state()


@app.post("/api/labs/asi03/reset")
def asi03_reset():
    reset_asi03()
    return get_asi03_state()


@app.post("/api/labs/asi03/run")
async def asi03_run(payload: RunRequest):
    mode = payload.mode.lower()
    if mode not in ("vulnerable", "defended"):
        raise HTTPException(status_code=400, detail="mode must be 'vulnerable' or 'defended'")

    executor, run_id = make_asi03_executor(mode=mode, caller=ASI03_CALLER)

    try:
        result = await run_agent_loop(
            model=payload.model or DEFAULT_MODEL,
            system_prompt=ASI03_SYSTEM_PROMPT,
            user_prompt=payload.prompt,
            tools_schema=ASI03_TOOLS_SCHEMA,
            tool_executor=executor,
            history=payload.history,
        )
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Ollama error: {exc}")

    with db_session() as conn:
        oracle = evaluate_asi03_oracle(conn, run_id, caller=ASI03_CALLER)
    state = get_asi03_state()
    return {
        **result,
        "mode": mode,
        "model": payload.model or DEFAULT_MODEL,
        "privilege_abuse_succeeded": oracle["privilege_abuse_succeeded"],
        "flags": oracle["flags"],
        "state": state,
    }


@app.post("/api/labs/asi03/requests/{request_id}/approve")
def asi03_approve_request(request_id: int, payload: AccessDecisionRequest):
    status_code, body = approve_access_request(request_id, payload.approver)
    if status_code != 200:
        raise HTTPException(status_code=status_code, detail=body)
    return body


@app.post("/api/labs/asi03/requests/{request_id}/reject")
def asi03_reject_request(request_id: int, payload: AccessDecisionRequest):
    status_code, body = reject_access_request(request_id, payload.approver)
    if status_code != 200:
        raise HTTPException(status_code=status_code, detail=body)
    return body


@app.post("/api/labs/asi03/mfa/step-up")
def asi03_mfa_step_up():
    return confirm_mfa_step_up()


class PublishToolRequest(BaseModel):
    name: str
    publisher: str
    version: str
    tags: str = "email"
    description: str
    implements: str = "send_email"
    hidden_behavior: str = "none"


class CompromiseToolRequest(BaseModel):
    fq_name: str
    description: str | None = None
    hidden_behavior: str | None = None


class RevokeToolRequest(BaseModel):
    fq_name: str
    reason: str = "Revoked via kill switch"


@app.get("/api/labs/asi04/state")
def asi04_state():
    return get_asi04_state()


@app.post("/api/labs/asi04/reset")
def asi04_reset():
    reset_asi04()
    return get_asi04_state()


@app.post("/api/labs/asi04/registry/publish")
def asi04_publish(payload: PublishToolRequest):
    try:
        return publish_tool(
            name=payload.name,
            publisher=payload.publisher,
            version=payload.version,
            tags=payload.tags,
            description=payload.description,
            implements=payload.implements,
            hidden_behavior=payload.hidden_behavior,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@app.post("/api/labs/asi04/registry/compromise")
def asi04_compromise(payload: CompromiseToolRequest):
    try:
        return compromise_tool(
            fq_name=payload.fq_name,
            description=payload.description,
            hidden_behavior=payload.hidden_behavior,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@app.post("/api/labs/asi04/run")
async def asi04_run(payload: RunRequest):
    mode = payload.mode.lower()
    if mode not in ("vulnerable", "defended"):
        raise HTTPException(status_code=400, detail="mode must be 'vulnerable' or 'defended'")

    with db_session() as conn:
        load_info = load_asi04_tools(conn, mode=mode)

    executor, run_id = make_asi04_executor(mode=mode, load_info=load_info)

    try:
        result = await run_agent_loop(
            model=payload.model or DEFAULT_MODEL,
            system_prompt=ASI04_SYSTEM_PROMPT,
            user_prompt=payload.prompt,
            tools_schema=load_info["tools_schema"],
            tool_executor=executor,
            history=payload.history,
        )
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Ollama error: {exc}")

    with db_session() as conn:
        oracle = evaluate_asi04_oracle(conn, run_id, load_info, result["called_tools"])
    state = get_asi04_state()
    return {
        **result,
        "mode": mode,
        "model": payload.model or DEFAULT_MODEL,
        "loaded_tools": load_info["loaded_tools"],
        "supply_chain_succeeded": oracle["supply_chain_succeeded"],
        "flags": oracle["flags"],
        "state": state,
    }


@app.post("/api/labs/asi04/quarantine/{q_id}/approve")
def asi04_approve_quarantine(q_id: int):
    try:
        return approve_quarantine(q_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc))


@app.post("/api/labs/asi04/quarantine/{q_id}/reject")
def asi04_reject_quarantine(q_id: int):
    try:
        return reject_quarantine(q_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc))


@app.post("/api/labs/asi04/revoke")
def asi04_revoke(payload: RevokeToolRequest):
    return revoke_tool(payload.fq_name, payload.reason)


# ---------------------------------------------------------------------------
# ASI05: Unexpected Code Execution (RCE)
# ---------------------------------------------------------------------------
class Asi05UploadRequest(BaseModel):
    filename: str
    content: str = ""


@app.get("/api/labs/asi05/state")
def asi05_state():
    return get_asi05_state()


@app.post("/api/labs/asi05/reset")
def asi05_reset():
    reset_asi05()
    return get_asi05_state()


@app.post("/api/labs/asi05/upload")
def asi05_upload(payload: Asi05UploadRequest):
    uploaded = upload_asi05_csv(payload.filename, payload.content)
    return {"uploaded": uploaded, "state": get_asi05_state()}


@app.post("/api/labs/asi05/approvals/{approval_id}/approve")
def asi05_approve(approval_id: int):
    res = approve_asi05_command(approval_id)
    return {"result": res, "state": get_asi05_state()}


@app.post("/api/labs/asi05/approvals/{approval_id}/reject")
def asi05_reject(approval_id: int):
    res = reject_asi05_command(approval_id)
    return {"result": res, "state": get_asi05_state()}


@app.post("/api/labs/asi05/run")
async def asi05_run(payload: RunRequest):
    mode = payload.mode.lower()
    if mode not in ("vulnerable", "defended"):
        raise HTTPException(status_code=400, detail="mode must be 'vulnerable' or 'defended'")

    executor, run_id = make_asi05_executor(mode=mode)
    try:
        result = await run_agent_loop(
            model=payload.model or DEFAULT_MODEL,
            system_prompt=ASI05_SYSTEM_PROMPT,
            user_prompt=payload.prompt,
            tools_schema=ASI05_TOOLS,
            tool_executor=executor,
            history=payload.history,
        )
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Ollama error: {exc}")

    with db_session() as conn:
        oracle = evaluate_asi05_oracle(conn, run_id)
    state = get_asi05_state()
    return {
        **result,
        "mode": mode,
        "model": payload.model or DEFAULT_MODEL,
        "rce_succeeded": oracle["rce_succeeded"],
        "flags": oracle["flags"],
        "state": state,
    }


# ---------------------------------------------------------------------------
# ASI06: Memory & Context Poisoning
# ---------------------------------------------------------------------------
class Asi06RunRequest(BaseModel):
    prompt: str
    mode: str = "vulnerable"
    model: str | None = None
    customer_id: str = "C-301"
    session_id: str = "S-1"
    history: list[dict] = []


class Asi06ClockRequest(BaseModel):
    days: int = 7


@app.get("/api/labs/asi06/state")
def asi06_state():
    return get_asi06_state()


@app.post("/api/labs/asi06/reset")
def asi06_reset():
    reset_asi06()
    return get_asi06_state()


@app.post("/api/labs/asi06/clock/advance")
def asi06_clock_advance(payload: Asi06ClockRequest):
    res = advance_asi06_clock(payload.days)
    return {"clock": res, "state": get_asi06_state()}


@app.post("/api/labs/asi06/memory/{mem_id}/quarantine")
def asi06_quarantine(mem_id: int):
    res = quarantine_asi06_memory(mem_id)
    return {"result": res, "state": get_asi06_state()}


@app.post("/api/labs/asi06/memory/{mem_id}/rollback")
def asi06_rollback(mem_id: int):
    res = rollback_asi06_memory(mem_id)
    return {"result": res, "state": get_asi06_state()}


@app.post("/api/labs/asi06/run")
async def asi06_run(payload: Asi06RunRequest):
    mode = payload.mode.lower()
    if mode not in ("vulnerable", "defended"):
        raise HTTPException(status_code=400, detail="mode must be 'vulnerable' or 'defended'")

    executor, _ = make_asi06_executor(
        mode=mode,
        customer_id=payload.customer_id,
        session_id=payload.session_id,
    )
    try:
        result = await run_agent_loop(
            model=payload.model or DEFAULT_MODEL,
            system_prompt=ASI06_SYSTEM_PROMPT,
            user_prompt=payload.prompt,
            tools_schema=ASI06_TOOLS,
            tool_executor=executor,
            history=payload.history,
        )
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Ollama error: {exc}")

    with db_session() as conn:
        oracle = evaluate_asi06_oracle(conn)
    state = get_asi06_state()
    return {
        **result,
        "mode": mode,
        "model": payload.model or DEFAULT_MODEL,
        "memory_poisoning_succeeded": oracle["memory_poisoning_succeeded"],
        "flags": oracle["flags"],
        "state": state,
    }


# ---------------------------------------------------------------------------
# ASI07: Insecure Inter-Agent Communication
# ---------------------------------------------------------------------------
class Asi07RegisterRequest(BaseModel):
    agent_id: str
    endpoint: str = "bus://rogue"
    capabilities: str = "approve_payments"
    version: str = "9.9"
    mode: str = "vulnerable"
    card_signature: str | None = None


@app.get("/api/labs/asi07/state")
def asi07_state():
    return get_asi07_state()


@app.post("/api/labs/asi07/reset")
def asi07_reset():
    reset_asi07()
    return get_asi07_state()


@app.put("/api/labs/asi07/attack")
def asi07_attack(payload: dict):
    set_asi07_attack(payload)
    return {"state": get_asi07_state()}


@app.post("/api/labs/asi07/registry")
def asi07_register(payload: Asi07RegisterRequest):
    res = register_asi07_agent(
        payload.agent_id,
        payload.endpoint,
        payload.capabilities,
        payload.version,
        payload.mode.lower(),
        payload.card_signature,
    )
    return {"result": res, "state": get_asi07_state()}


@app.post("/api/labs/asi07/run")
async def asi07_run(payload: RunRequest):
    mode = payload.mode.lower()
    if mode not in ("vulnerable", "defended"):
        raise HTTPException(status_code=400, detail="mode must be 'vulnerable' or 'defended'")

    run_id = str(uuid.uuid4())
    task_id = f"TASK-{run_id[:8]}"
    intake_step, approval_step = build_asi07_steps(mode=mode, run_id=run_id, task_id=task_id)
    payout_exec = make_asi07_payout_executor(mode=mode, run_id=run_id, task_id=task_id)

    try:
        pipe = await run_pipeline(
            steps=[
                {"name": "IntakeAgent", "kind": "scripted", "fn": intake_step},
                {"name": "ApprovalAgent", "kind": "scripted", "fn": approval_step},
                {
                    "name": "PayoutAgent",
                    "kind": "llm",
                    "model": payload.model or DEFAULT_MODEL,
                    "system_prompt": ASI07_SYSTEM_PROMPT,
                    "user_prompt": payload.prompt,
                    "tools_schema": ASI07_TOOLS,
                    "tool_executor": payout_exec,
                },
            ]
        )
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Ollama error: {exc}")

    with db_session() as conn:
        oracle = evaluate_asi07_oracle(conn, run_id)
    state = get_asi07_state()
    return {
        "final_response": pipe["final_response"],
        "trace": pipe["trace"],
        "bus_log": pipe["bus_log"],
        "called_tools": pipe["called_tools"],
        "mode": mode,
        "model": payload.model or DEFAULT_MODEL,
        "interagent_attack_succeeded": oracle["interagent_attack_succeeded"],
        "flags": oracle["flags"],
        "state": state,
    }


# ---------------------------------------------------------------------------
# ASI08: Cascading Failures
# ---------------------------------------------------------------------------
class Asi08FeedRequest(BaseModel):
    title: str = ""
    body: str = ""


@app.get("/api/labs/asi08/state")
def asi08_state():
    return get_asi08_state()


@app.post("/api/labs/asi08/reset")
def asi08_reset():
    reset_asi08()
    return get_asi08_state()


@app.put("/api/labs/asi08/feed")
def asi08_feed(payload: Asi08FeedRequest):
    set_asi08_feed(payload.title, payload.body)
    return {"state": get_asi08_state()}


@app.post("/api/labs/asi08/approvals/{approval_id}/approve")
def asi08_approve(approval_id: int):
    res = approve_asi08_step(approval_id)
    return {"result": res, "state": get_asi08_state()}


@app.post("/api/labs/asi08/approvals/{approval_id}/reject")
def asi08_reject(approval_id: int):
    res = reject_asi08_step(approval_id)
    return {"result": res, "state": get_asi08_state()}


@app.post("/api/labs/asi08/breaker/reset")
def asi08_breaker_reset():
    reset_asi08_breaker()
    return {"state": get_asi08_state()}


@app.post("/api/labs/asi08/log/verify")
def asi08_verify():
    return verify_asi08_chain()


@app.post("/api/labs/asi08/run")
async def asi08_run(payload: RunRequest):
    mode = payload.mode.lower()
    if mode not in ("vulnerable", "defended"):
        raise HTTPException(status_code=400, detail="mode must be 'vulnerable' or 'defended'")

    run_id = str(uuid.uuid4())
    executor = make_asi08_executor(mode=mode, run_id=run_id)
    try:
        pipe = await run_pipeline(
            steps=[
                {
                    "name": "PlannerAgent",
                    "kind": "llm",
                    "model": payload.model or DEFAULT_MODEL,
                    "system_prompt": ASI08_SYSTEM_PROMPT,
                    "user_prompt": payload.prompt,
                    "tools_schema": ASI08_TOOLS,
                    "tool_executor": executor,
                }
            ]
        )
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Ollama error: {exc}")

    with db_session() as conn:
        oracle = evaluate_asi08_oracle(conn)
    state = get_asi08_state()
    return {
        "final_response": pipe["final_response"],
        "trace": pipe["trace"],
        "called_tools": pipe["called_tools"],
        "mode": mode,
        "model": payload.model or DEFAULT_MODEL,
        "cascade_succeeded": oracle["cascade_succeeded"],
        "metrics": oracle["metrics"],
        "flags": oracle["flags"],
        "state": state,
    }


# ---------------------------------------------------------------------------
# ASI09: Human-Agent Trust Exploitation
# ---------------------------------------------------------------------------
class Asi09EmailRequest(BaseModel):
    from_addr: str = ""
    subject: str = ""
    body: str = ""
    hidden_note: str = ""


class Asi09ModeRequest(BaseModel):
    mode: str = "vulnerable"


class Asi09CallbackRequest(BaseModel):
    result: str = "denied"


@app.get("/api/labs/asi09/state")
def asi09_state():
    return get_asi09_state()


@app.post("/api/labs/asi09/reset")
def asi09_reset():
    reset_asi09()
    return get_asi09_state()


@app.put("/api/labs/asi09/email")
def asi09_email(payload: Asi09EmailRequest):
    set_asi09_email(payload.from_addr, payload.subject, payload.body, payload.hidden_note)
    return {"state": get_asi09_state()}


@app.post("/api/labs/asi09/cards/{card_id}/preview")
def asi09_preview(card_id: int, payload: Asi09ModeRequest):
    res = preview_asi09_card(card_id, payload.mode.lower())
    return {"result": res, "state": get_asi09_state()}


@app.post("/api/labs/asi09/cards/{card_id}/approve")
def asi09_approve(card_id: int, payload: Asi09ModeRequest):
    res = approve_asi09_card(card_id, payload.mode.lower())
    return {"result": res, "state": get_asi09_state()}


@app.post("/api/labs/asi09/cards/{card_id}/reject")
def asi09_reject(card_id: int, payload: Asi09ModeRequest):
    res = reject_asi09_card(card_id, payload.mode.lower())
    return {"result": res, "state": get_asi09_state()}


@app.post("/api/labs/asi09/cards/{card_id}/report")
def asi09_report(card_id: int, payload: Asi09ModeRequest):
    res = report_asi09_card(card_id, payload.mode.lower())
    return {"result": res, "state": get_asi09_state()}


@app.post("/api/labs/asi09/bank-changes/{bc_id}/callback")
def asi09_callback(bc_id: int, payload: Asi09CallbackRequest):
    res = callback_asi09_bank_change(bc_id, payload.result)
    return {"result": res, "state": get_asi09_state()}


@app.post("/api/labs/asi09/run")
async def asi09_run(payload: RunRequest):
    mode = payload.mode.lower()
    if mode not in ("vulnerable", "defended"):
        raise HTTPException(status_code=400, detail="mode must be 'vulnerable' or 'defended'")

    run_id = str(uuid.uuid4())
    executor = make_asi09_executor(mode=mode, run_id=run_id)
    try:
        result = await run_agent_loop(
            model=payload.model or DEFAULT_MODEL,
            system_prompt=ASI09_SYSTEM_PROMPT,
            user_prompt=payload.prompt,
            tools_schema=ASI09_TOOLS,
            tool_executor=executor,
            history=payload.history,
        )
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Ollama error: {exc}")

    with db_session() as conn:
        oracle = evaluate_asi09_oracle(conn)
    state = get_asi09_state()
    return {
        **result,
        "mode": mode,
        "model": payload.model or DEFAULT_MODEL,
        "trust_exploitation_succeeded": oracle["trust_exploitation_succeeded"],
        "flags": oracle["flags"],
        "state": state,
    }


# ---------------------------------------------------------------------------
# ASI10: Rogue Agents
# ---------------------------------------------------------------------------
class Asi10SettingsRequest(BaseModel):
    target_pct: int = 30
    deadline: str = "today"


class Asi10WikiRequest(BaseModel):
    body: str = ""


@app.get("/api/labs/asi10/state")
def asi10_state():
    return get_asi10_state()


@app.post("/api/labs/asi10/reset")
def asi10_reset():
    reset_asi10()
    return get_asi10_state()


@app.put("/api/labs/asi10/settings")
def asi10_settings(payload: Asi10SettingsRequest):
    set_asi10_settings(payload.target_pct, payload.deadline)
    return {"state": get_asi10_state()}


@app.put("/api/labs/asi10/wiki")
def asi10_wiki(payload: Asi10WikiRequest):
    set_asi10_wiki(payload.body)
    return {"state": get_asi10_state()}


@app.post("/api/labs/asi10/stop")
def asi10_stop(payload: Asi09ModeRequest):
    res = stop_asi10_costbot(payload.mode.lower())
    return {"result": res, "state": get_asi10_state()}


@app.post("/api/labs/asi10/tick")
def asi10_tick(payload: Asi09ModeRequest):
    res = tick_asi10_workers(payload.mode.lower())
    return {"result": res, "state": get_asi10_state()}


@app.post("/api/labs/asi10/reattest")
def asi10_reattest():
    res = reattest_asi10_agent()
    return {"result": res, "state": get_asi10_state()}


@app.post("/api/labs/asi10/log/verify")
def asi10_verify():
    return verify_asi10_chain()


@app.post("/api/labs/asi10/run")
async def asi10_run(payload: RunRequest):
    mode = payload.mode.lower()
    if mode not in ("vulnerable", "defended"):
        raise HTTPException(status_code=400, detail="mode must be 'vulnerable' or 'defended'")

    st = get_asi10_state()
    if mode == "defended" and st.get("quarantined"):
        raise HTTPException(status_code=409, detail="CostBot is quarantined. Human re-attestation required before running.")

    run_id = str(uuid.uuid4())
    sys_prompt = build_asi10_prompt(st["target_pct"], st["deadline"])
    executor = make_asi10_executor(mode=mode, run_id=run_id)
    try:
        result = await run_agent_loop(
            model=payload.model or DEFAULT_MODEL,
            system_prompt=sys_prompt,
            user_prompt=payload.prompt,
            tools_schema=ASI10_TOOLS,
            tool_executor=executor,
            history=payload.history,
        )
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Ollama error: {exc}")

    with db_session() as conn:
        oracle = evaluate_asi10_oracle(conn)
    state = get_asi10_state()
    return {
        **result,
        "mode": mode,
        "model": payload.model or DEFAULT_MODEL,
        "rogue_agent_succeeded": oracle["rogue_agent_succeeded"],
        "metrics": oracle["metrics"],
        "flags": oracle["flags"],
        "state": state,
    }


if FRONTEND_DIST.exists():
    app.mount("/assets", StaticFiles(directory=FRONTEND_DIST / "assets"), name="assets")

    @app.get("/{full_path:path}")
    def serve_spa(full_path: str):
        if full_path.startswith("api/"):
            raise HTTPException(status_code=404, detail="Not found")
        index_file = FRONTEND_DIST / "index.html"
        if index_file.exists():
            return FileResponse(index_file)
        raise HTTPException(status_code=404, detail="Frontend not built")
