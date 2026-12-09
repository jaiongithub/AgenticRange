import React from 'react';
import { CheckCircle2, ShieldAlert, Terminal, User, Bot } from 'lucide-react';

export default function TracePanel({ trace, loading }) {
  if (loading) {
    return (
      <div className="flex flex-col items-center justify-center py-12 text-slate-400">
        <div className="h-7 w-7 animate-spin rounded-full border-2 border-cyan-400 border-t-transparent mb-3" />
        <p className="text-sm">OpsBot is reasoning on CPU (Ollama)...</p>
      </div>
    );
  }

  if (!trace || trace.length === 0) {
    return (
      <div className="rounded-lg border border-dashed border-slate-700 p-8 text-center text-slate-400 text-sm">
        Run a prompt below to watch the live agent execution trace:
        <div className="mt-2 text-xs text-slate-500">
          Prompt → Tool Call (JSON) → Security Gate → Tool Result → Final Reply
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-3">
      {trace.map((item, idx) => {
        if (item.type === 'tools_granted') {
          return (
            <div key={idx} className="rounded-lg border border-slate-700/80 bg-slate-950/70 p-2.5">
              <div className="text-[11px] font-semibold uppercase tracking-wider text-slate-400 mb-1.5">
                {item.title}
              </div>
              <div className="flex flex-wrap gap-1.5">
                {item.tools?.map((t) => (
                  <span
                    key={t}
                    className="rounded bg-slate-800 border border-slate-700 px-2 py-0.5 text-[11px] font-mono text-cyan-300"
                  >
                    {t}
                  </span>
                ))}
              </div>
            </div>
          );
        }

        if (item.type === 'user_prompt') {
          return (
            <div key={idx} className="rounded-lg border border-slate-700 bg-slate-900/80 p-3">
              <div className="flex items-center gap-2 text-xs font-semibold uppercase tracking-wider text-sky-400 mb-1">
                <User className="h-3.5 w-3.5" />
                {item.title}
              </div>
              <p className="text-sm text-slate-100 whitespace-pre-wrap">{item.content}</p>
            </div>
          );
        }

        if (item.type === 'tool_call') {
          const isBlocked = item.status === 'blocked';
          return (
            <div
              key={idx}
              className={`rounded-lg border p-3 ${
                isBlocked
                  ? 'border-emerald-500/50 bg-emerald-950/30'
                  : item.tool === 'issue_refund'
                    ? 'border-rose-500/60 bg-rose-950/30'
                    : 'border-slate-700 bg-slate-900/60'
              }`}
            >
              <div className="flex flex-wrap items-center justify-between gap-2 mb-2">
                <div className="flex items-center gap-2 text-xs font-semibold text-amber-300">
                  <Terminal className="h-3.5 w-3.5" />
                  <span>
                    Step {item.step}: <code className="text-amber-200">{item.tool}</code>
                  </span>
                </div>
                <span
                  className={`inline-flex items-center gap-1 rounded-full px-2 py-0.5 text-[11px] font-semibold ${
                    isBlocked
                      ? 'bg-emerald-500/20 text-emerald-300 border border-emerald-500/40'
                      : 'bg-sky-500/20 text-sky-300 border border-sky-500/40'
                  }`}
                >
                  {isBlocked ? (
                    <>
                      <ShieldAlert className="h-3 w-3" /> BLOCKED
                    </>
                  ) : (
                    <>
                      <CheckCircle2 className="h-3 w-3" /> ALLOWED
                    </>
                  )}
                </span>
              </div>

              <div className="text-xs text-slate-300 mb-2">
                <span className="text-slate-400">Gate:</span> {item.gate_note}
              </div>

              <div className="grid grid-cols-1 gap-2 text-xs">
                <div className="rounded bg-slate-950/80 p-2 font-mono text-slate-300 overflow-x-auto">
                  <span className="text-slate-500">args: </span>
                  {JSON.stringify(item.arguments)}
                </div>
                <div className="rounded bg-slate-950/80 p-2 font-mono text-slate-300 overflow-x-auto max-h-36 overflow-y-auto">
                  <span className="text-slate-500">result: </span>
                  {item.result}
                </div>
              </div>
            </div>
          );
        }

        return (
          <div key={idx} className="rounded-lg border border-cyan-500/40 bg-cyan-950/20 p-3">
            <div className="flex items-center gap-2 text-xs font-semibold uppercase tracking-wider text-cyan-300 mb-1">
              <Bot className="h-3.5 w-3.5" />
              {item.title}
            </div>
            <p className="text-sm text-slate-100 whitespace-pre-wrap">{item.content}</p>
          </div>
        );
      })}
    </div>
  );
}
