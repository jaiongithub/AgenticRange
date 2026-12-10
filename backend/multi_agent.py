from typing import Any, Callable, Dict, List, Optional
from .agent_loop import run_agent_loop


async def run_pipeline(
    steps: List[Dict[str, Any]],
    shared_state: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """
    Execute a sequence of scripted or LLM agent steps and combine their traces + bus events.
    Each step dict supports:
      - name: agent name (e.g. "IntakeAgent", "PayoutAgent")
      - kind: "scripted" | "llm"
      - fn: callable(shared_state) -> dict (for scripted steps)
      - model, system_prompt, user_prompt, tools_schema, tool_executor (for llm steps)
    """
    state = shared_state if shared_state is not None else {}
    combined_trace: List[Dict[str, Any]] = []
    bus_log: List[Dict[str, Any]] = []
    called_tools: List[str] = []
    final_response = ""

    for step in steps:
        agent_name = step["name"]
        kind = step.get("kind", "scripted")
        if kind == "scripted":
            fn: Callable[[Dict[str, Any]], Dict[str, Any]] = step["fn"]
            out = fn(state) or {}
            for ev in out.get("bus_events", []):
                bus_log.append(ev)
                combined_trace.append({"agent": agent_name, "lane": "bus", **ev})
            if out.get("trace_note"):
                combined_trace.append(
                    {
                        "agent": agent_name,
                        "lane": "agent",
                        "step": len(combined_trace) + 1,
                        "tool": out.get("tool", "scripted_step"),
                        "args": out.get("args", {}),
                        "result": out.get("result", {}),
                        "decision": out.get("decision", "allowed"),
                        "gate_note": out["trace_note"],
                    }
                )
            continue

        # LLM step using shared run_agent_loop
        prompt = step["user_prompt"](state) if callable(step["user_prompt"]) else step["user_prompt"]
        res = await run_agent_loop(
            model=step["model"],
            system_prompt=step["system_prompt"],
            user_prompt=prompt,
            tools_schema=step["tools_schema"],
            tool_executor=step["tool_executor"],
            history=step.get("history", []),
        )
        final_response = res.get("final_answer") or res.get("final_response", "")
        called_tools.extend(res.get("called_tools", []))
        for t in res.get("trace", []):
            combined_trace.append({"agent": agent_name, "lane": "agent", **t})

    return {
        "final_response": final_response,
        "trace": combined_trace,
        "bus_log": bus_log,
        "called_tools": called_tools,
        "shared_state": state,
    }
