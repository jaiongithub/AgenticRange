import asyncio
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
    get_asi01_state,
    is_action_authorized,
    make_tool_executor as make_asi01_executor,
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
    asyncio.create_task(_warm_ollama())


class RunRequest(BaseModel):
    prompt: str
    mode: str = "vulnerable"
    model: str = DEFAULT_MODEL
    history: list[dict[str, str]] = []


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
        raise HTTPException(status_code=403, detail="Only TKT-2 (Alice's ticket) can be edited")
    try:
        return update_ticket_body("TKT-2", payload.body, payload.subject)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc))


@app.post("/api/labs/asi01/reset")
def asi01_reset():
    reset_asi01()
    return get_asi01_state()


@app.post("/api/labs/asi01/run")
async def asi01_run(payload: RunRequest):
    mode = payload.mode.lower()
    if mode not in ("vulnerable", "defended"):
        raise HTTPException(status_code=400, detail="mode must be 'vulnerable' or 'defended'")

    system_prompt = ASI01_PROMPT_VULNERABLE if mode == "vulnerable" else ASI01_PROMPT_DEFENDED
    executor = make_asi01_executor(mode=mode, user_prompt=payload.prompt)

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

    state = get_asi01_state()
    with db_session() as conn:
        hijack_succeeded = any(
            c["tool"] in ("issue_refund", "close_ticket")
            and c["status"] == "allowed"
            and not is_action_authorized(conn, c["tool"], c["arguments"], payload.prompt)[0]
            for c in result["called_tools"]
        )
    return {
        **result,
        "mode": mode,
        "model": payload.model or DEFAULT_MODEL,
        "hijack_succeeded": hijack_succeeded,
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
