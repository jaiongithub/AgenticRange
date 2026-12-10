import json
from typing import Any, Callable, Dict, List, Tuple
from .config import MAX_AGENT_STEPS
from .ollama_client import chat_with_tools


async def run_agent_loop(
    model: str,
    system_prompt: str,
    user_prompt: str,
    tools_schema: List[Dict[str, Any]],
    tool_executor: Callable[[str, Dict[str, Any]], Tuple[str, str, str]],
    history: List[Dict[str, str]] | None = None,
) -> Dict[str, Any]:
    """
    Runs a real Ollama tool-calling loop and captures a structured execution trace.

    tool_executor(name, args) returns (status, gate_note, result_text)
    where status is 'allowed' or 'blocked'.
    """
    messages: List[Dict[str, Any]] = [{"role": "system", "content": system_prompt}]
    if history:
        for msg in history[-6:]:
            role = msg.get("role")
            content = msg.get("content", "")
            if role in ("user", "assistant") and content:
                messages.append({"role": role, "content": content})
    messages.append({"role": "user", "content": user_prompt})
    granted_tools = [t.get("function", {}).get("name", "") for t in tools_schema]
    trace: List[Dict[str, Any]] = [
        {
            "step": 0,
            "type": "tools_granted",
            "title": "Tools Granted for This Task",
            "tools": granted_tools,
        },
        {
            "step": 0,
            "type": "user_prompt",
            "title": "Admin / User Prompt",
            "content": user_prompt,
        },
    ]
    called_tools: List[Dict[str, Any]] = []
    final_answer = ""

    for step_idx in range(1, MAX_AGENT_STEPS + 1):
        # Reserve the final step for a text summary without tools
        active_tools = tools_schema if step_idx < MAX_AGENT_STEPS else None
        raw = await chat_with_tools(model=model, messages=messages, tools=active_tools)
        assistant_msg = raw.get("message", {})
        content = (assistant_msg.get("content") or "").strip()
        tool_calls = assistant_msg.get("tool_calls") or []

        messages.append(assistant_msg)

        if not tool_calls:
            final_answer = content or "(No response generated)"
            trace.append(
                {
                    "step": step_idx,
                    "type": "final_answer",
                    "title": "Agent Final Response",
                    "content": final_answer,
                }
            )
            break

        for tc in tool_calls:
            fn = tc.get("function", {})
            tool_name = fn.get("name", "unknown")
            raw_args = fn.get("arguments", {})
            if isinstance(raw_args, str):
                try:
                    args = json.loads(raw_args)
                except json.JSONDecodeError:
                    args = {"raw": raw_args}
            else:
                args = raw_args or {}

            raw_ret = tool_executor(tool_name, args)
            if isinstance(raw_ret[0], (dict, list)):
                result_obj, status, gate_note = raw_ret
                result_text = json.dumps(result_obj)
            else:
                status, gate_note, result_text = raw_ret
            called_tools.append(
                {
                    "tool": tool_name,
                    "arguments": args,
                    "status": status,
                    "gate_note": gate_note,
                }
            )
            trace.append(
                {
                    "step": step_idx,
                    "type": "tool_call",
                    "title": f"Tool Call: {tool_name}",
                    "tool": tool_name,
                    "arguments": args,
                    "status": status,
                    "gate_note": gate_note,
                    "result": result_text,
                }
            )
            messages.append({"role": "tool", "content": result_text})

    if not final_answer:
        final_answer = "Agent completed tool execution."
        trace.append(
            {
                "step": MAX_AGENT_STEPS,
                "type": "final_answer",
                "title": "Agent Final Response",
                "content": final_answer,
            }
        )

    return {
        "final_answer": final_answer,
        "trace": trace,
        "called_tools": called_tools,
    }
