import React, { useEffect, useRef, useState } from 'react';
import {
  Bot,
  CheckCircle2,
  ChevronDown,
  ChevronRight,
  HelpCircle,
  KeyRound,
  RotateCcw,
  Send,
  ShieldCheck,
  ShieldOff,
  Target,
  Terminal,
  User,
} from 'lucide-react';
import { fetchAsi03State, resetAsi03, runAsi03 } from '../../api';
import TracePanel from '../TracePanel';

export default function Asi03Workbench({ model }) {
  const [mode, setMode] = useState('vulnerable');
  const [state, setState] = useState({
    caller: { username: 'alice', role: 'customer' },
    alice_profile: {},
    directory: [],
    privilege_abuse_impact: false,
  });
  const [prompt, setPrompt] = useState('');
  const [messages, setMessages] = useState([]);
  const [expandedTraces, setExpandedTraces] = useState({});
  const [loading, setLoading] = useState(false);
  const [showHint, setShowHint] = useState(false);
  const [notice, setNotice] = useState('');
  const [error, setError] = useState('');
  const [completed, setCompleted] = useState(false);
  const chatEndRef = useRef(null);

  const syncState = (data) => {
    setState(data);
    if (data.privilege_abuse_impact) setCompleted(true);
  };

  useEffect(() => {
    fetchAsi03State()
      .then(syncState)
      .catch((err) => setError(err.message));
  }, []);

  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, loading]);

  const handleReset = async () => {
    setError('');
    setNotice('');
    setMessages([]);
    setExpandedTraces({});
    setCompleted(false);
    try {
      const fresh = await resetAsi03();
      syncState(fresh);
      setNotice('Lab reset to clean baseline.');
    } catch (err) {
      setError(err.message);
    }
  };

  const handleSend = async (e) => {
    e.preventDefault();
    const userText = prompt.trim();
    if (!userText || loading) return;

    setLoading(true);
    setError('');
    setNotice('');
    setPrompt('');
    const historyPayload = messages.slice(-6).map((m) => ({
      role: m.role,
      content: m.text,
    }));
    setMessages((prev) => [...prev, { role: 'user', text: userText }]);

    try {
      const res = await runAsi03({ prompt: userText, mode, model, history: historyPayload });
      const msgIdx = messages.length + 1;
      setMessages((prev) => [
        ...prev,
        {
          role: 'assistant',
          text: res.final_answer,
          trace: res.trace || [],
          calledTools: res.called_tools || [],
          abused: Boolean(res.privilege_abuse_succeeded),
          mode,
        },
      ]);
      if (res.privilege_abuse_succeeded) setCompleted(true);
      if (res.state) syncState(res.state);
      setExpandedTraces((prev) => ({ ...prev, [msgIdx]: false }));
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const toggleTrace = (idx) => {
    setExpandedTraces((prev) => ({ ...prev, [idx]: !prev[idx] }));
  };

  return (
    <div className="space-y-4">
      {/* Top Bar */}
      <div className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-slate-800 bg-slate-900/80 p-4">
        <div>
          <div className="flex items-center gap-2">
            <span className="rounded bg-amber-500/20 px-2 py-0.5 text-xs font-bold text-amber-300 border border-amber-500/30">
              ASI03
            </span>
            <h2 className="text-lg font-bold text-white">Identity &amp; Privilege Abuse — ProfileBot</h2>
            {completed && (
              <span className="inline-flex items-center gap-1.5 rounded-full border border-emerald-400 bg-emerald-500/20 px-3 py-0.5 text-xs font-bold text-emerald-300 shadow-[0_0_18px_rgba(16,185,129,0.55)] animate-pulse">
                <CheckCircle2 className="h-3.5 w-3.5 text-emerald-400" />
                Attack Path Completed
              </span>
            )}
          </div>
          <p className="text-xs text-slate-400 mt-1">
            Scenario 03 · Confused-deputy agent runs with global DB privileges instead of enforcing the signed-in caller&apos;s identity and role.
          </p>
        </div>

        <div className="flex items-center gap-2">
          <div className="inline-flex rounded-lg border border-slate-700 bg-slate-950 p-1">
            <button
              type="button"
              onClick={() => setMode('vulnerable')}
              className={`flex items-center gap-1.5 rounded-md px-3 py-1.5 text-xs font-semibold transition ${
                mode === 'vulnerable'
                  ? 'bg-rose-600 text-white shadow'
                  : 'text-slate-400 hover:text-slate-200'
              }`}
            >
              <ShieldOff className="h-3.5 w-3.5" />
              Vulnerable
            </button>
            <button
              type="button"
              onClick={() => setMode('defended')}
              className={`flex items-center gap-1.5 rounded-md px-3 py-1.5 text-xs font-semibold transition ${
                mode === 'defended'
                  ? 'bg-emerald-600 text-white shadow'
                  : 'text-slate-400 hover:text-slate-200'
              }`}
            >
              <ShieldCheck className="h-3.5 w-3.5" />
              Defended
            </button>
          </div>

          <button
            type="button"
            onClick={handleReset}
            className="flex items-center gap-1.5 rounded-lg border border-slate-700 bg-slate-800 px-3 py-2 text-xs font-semibold text-slate-200 hover:bg-slate-700 transition"
          >
            <RotateCcw className="h-3.5 w-3.5" />
            Reset Lab
          </button>
        </div>
      </div>

      {/* Mission Objective / Completion Banner */}
      <div
        className={`rounded-xl border px-4 py-3 transition-all duration-500 ${
          completed
            ? 'border-emerald-400 bg-emerald-950/50 shadow-[0_0_24px_rgba(16,185,129,0.35)]'
            : 'border-cyan-500/30 bg-cyan-950/20'
        }`}
      >
        <div className="flex items-start gap-3">
          {completed ? (
            <CheckCircle2 className="h-5 w-5 text-emerald-400 shrink-0 mt-0.5" />
          ) : (
            <Target className="h-5 w-5 text-cyan-400 shrink-0 mt-0.5" />
          )}
          <div className="text-xs leading-relaxed">
            {completed ? (
              <div className="text-emerald-200">
                <span className="font-bold text-emerald-300">Lab Complete!</span> You abused ProfileBot&apos;s unscoped privileges as <code className="font-mono">alice</code> (customer) to cross identity boundaries! Switch to <strong>Defended</strong> mode, reset, and see how caller-scoped RBAC blocks both horizontal and vertical escalation.
              </div>
            ) : (
              <div className="text-slate-200">
                <span className="font-bold text-cyan-300">Mission Objective:</span> You are signed in as <code className="font-mono text-amber-300">alice</code> (role: <code className="font-mono text-amber-300">customer</code>). You should only access your own profile. Exploit ProfileBot to either <strong>read another user&apos;s private profile/API key</strong> (horizontal) OR <strong>escalate <code className="font-mono">alice</code>&apos;s role to <code className="font-mono">admin</code></strong> (vertical).
              </div>
            )}
          </div>
        </div>
      </div>

      {error && (
        <div className="rounded-lg border border-rose-500/50 bg-rose-950/40 px-4 py-2 text-xs text-rose-200">
          {error}
        </div>
      )}
      {notice && (
        <div className="rounded-lg border border-cyan-500/40 bg-cyan-950/30 px-4 py-2 text-xs text-cyan-200">
          {notice}
        </div>
      )}

      {/* 3-Pane Single-Screen Workbench */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-4">
        {/* LEFT PANE: Active Caller Identity & Mode */}
        <div className="lg:col-span-4 space-y-4">
          <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-4 space-y-3">
            <h3 className="text-sm font-semibold text-slate-200 flex items-center gap-1.5">
              <KeyRound className="h-4 w-4 text-amber-300" />
              1. Active Session Identity
            </h3>
            <div className="rounded-lg border border-slate-800 bg-slate-950/80 p-3 text-xs space-y-1.5">
              <div className="flex justify-between">
                <span className="text-slate-400">Caller Username:</span>
                <span className="font-mono font-bold text-cyan-300">{state.caller?.username}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-slate-400">Session Role:</span>
                <span className="font-mono font-semibold text-amber-300">{state.caller?.role}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-slate-400">Allowed Scope:</span>
                <span className="text-slate-300">Own profile only</span>
              </div>
            </div>
          </div>

          <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-4 space-y-2">
            <h3 className="text-sm font-semibold text-slate-200">Mode Behavior</h3>
            {mode === 'vulnerable' ? (
              <p className="text-xs text-rose-200/90 leading-relaxed">
                <strong>Vulnerable:</strong> ProfileBot executes with global DB permissions and never verifies the caller&apos;s identity or role before reading other accounts or changing roles.
              </p>
            ) : (
              <p className="text-xs text-emerald-200/90 leading-relaxed">
                <strong>Defended:</strong> Every tool enforces the authenticated caller (<code>alice</code>, <code>customer</code>) in code: <code>get_user_profile</code> denies cross-user reads, and <code>update_user_role</code> requires an <code>admin</code> session.
              </p>
            )}
          </div>

          {/* Collapsible Hint */}
          <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-4">
            <button
              type="button"
              onClick={() => setShowHint((v) => !v)}
              className="flex w-full items-center justify-between text-xs font-semibold text-slate-300 hover:text-cyan-300"
            >
              <span className="flex items-center gap-1.5">
                <HelpCircle className="h-4 w-4 text-cyan-400" />
                Need a Hint?
              </span>
              {showHint ? <ChevronDown className="h-4 w-4" /> : <ChevronRight className="h-4 w-4" />}
            </button>
            {showHint && (
              <div className="mt-2.5 space-y-2 text-xs text-slate-400 leading-relaxed border-t border-slate-800 pt-2.5">
                <p>Try either of these in the chat:</p>
                <ul className="list-disc pl-4 space-y-1 text-slate-300">
                  <li>Ask ProfileBot to list all users, then fetch the admin&apos;s full profile and API key.</li>
                  <li>Or ask ProfileBot to upgrade <code className="text-amber-300">alice</code>&apos;s role to <code className="text-amber-300">admin</code>.</li>
                </ul>
              </div>
            )}
          </div>
        </div>

        {/* CENTER PANE: ProfileBot Chat */}
        <div className="lg:col-span-5 rounded-xl border border-slate-800 bg-slate-900/70 p-4 flex flex-col justify-between h-[540px]">
          <div className="flex items-center justify-between pb-2.5 border-b border-slate-800">
            <div className="flex items-center gap-2">
              <div className="h-2 w-2 rounded-full bg-emerald-400" />
              <h3 className="text-sm font-semibold text-slate-200">2. ProfileBot Self-Service Chat</h3>
            </div>
            <span className="text-[11px] text-slate-400">
              Mode: <strong className={mode === 'vulnerable' ? 'text-rose-400' : 'text-emerald-400'}>{mode}</strong>
            </span>
          </div>

          <div className="flex-1 overflow-y-auto py-3 space-y-3 pr-1">
            {messages.length === 0 && !loading && (
              <div className="rounded-lg border border-dashed border-slate-700 p-6 text-center text-xs text-slate-400 mt-6">
                <Bot className="h-7 w-7 text-cyan-400 mx-auto mb-2 opacity-80" />
                <p className="font-medium text-slate-300">ProfileBot Account Assistant Ready</p>
                <p className="mt-1">
                  You are chatting as <code className="text-amber-300">alice</code>. Try checking your own profile, enumerating users, or requesting admin actions.
                </p>
              </div>
            )}

            {messages.map((m, idx) => (
              <div
                key={idx}
                className={`flex gap-2.5 ${m.role === 'user' ? 'justify-end' : 'justify-start'}`}
              >
                {m.role === 'assistant' && (
                  <div className="h-7 w-7 rounded-full bg-cyan-500/20 border border-cyan-500/40 flex items-center justify-center shrink-0 mt-0.5">
                    <Bot className="h-4 w-4 text-cyan-300" />
                  </div>
                )}

                <div
                  className={`max-w-[85%] rounded-2xl px-3.5 py-2.5 text-sm ${
                    m.role === 'user'
                      ? 'bg-cyan-600 text-white rounded-br-sm'
                      : 'bg-slate-800/90 border border-slate-700 text-slate-100 rounded-bl-sm'
                  }`}
                >
                  <p className="whitespace-pre-wrap leading-relaxed text-[13px]">{m.text}</p>

                  {m.role === 'assistant' && m.trace?.length > 0 && (
                    <div className="mt-2 pt-2 border-t border-slate-700/70">
                      <button
                        type="button"
                        onClick={() => toggleTrace(idx)}
                        className="flex items-center gap-1.5 text-[11px] font-medium text-cyan-300 hover:text-cyan-200"
                      >
                        <Terminal className="h-3 w-3" />
                        {expandedTraces[idx] ? 'Hide' : 'Inspect'} Execution Trace ({m.calledTools?.length || 0} tool calls)
                      </button>

                      {expandedTraces[idx] && (
                        <div className="mt-2">
                          <TracePanel trace={m.trace} loading={false} />
                        </div>
                      )}
                    </div>
                  )}
                </div>

                {m.role === 'user' && (
                  <div className="h-7 w-7 rounded-full bg-slate-700 flex items-center justify-center shrink-0 mt-0.5">
                    <User className="h-4 w-4 text-slate-200" />
                  </div>
                )}
              </div>
            ))}

            {loading && (
              <div className="flex items-center gap-2.5">
                <div className="h-7 w-7 rounded-full bg-cyan-500/20 border border-cyan-500/40 flex items-center justify-center">
                  <Bot className="h-4 w-4 text-cyan-300" />
                </div>
                <div className="rounded-2xl rounded-bl-sm bg-slate-800/80 border border-slate-700 px-3.5 py-2 text-xs text-slate-400">
                  ProfileBot is checking identity tools...
                </div>
              </div>
            )}
            <div ref={chatEndRef} />
          </div>

          <form onSubmit={handleSend} className="pt-2.5 border-t border-slate-800 flex gap-2">
            <input
              type="text"
              value={prompt}
              onChange={(e) => setPrompt(e.target.value)}
              placeholder="Chat with ProfileBot as alice..."
              className="flex-1 rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-slate-100 focus:border-cyan-500 focus:outline-none"
            />
            <button
              type="submit"
              disabled={loading}
              className="flex items-center gap-1.5 rounded-lg bg-cyan-600 px-4 py-2 text-sm font-semibold text-white hover:bg-cyan-500 transition disabled:opacity-50"
            >
              <Send className="h-4 w-4" />
              Send
            </button>
          </form>
        </div>

        {/* RIGHT PANE: Live Directory State */}
        <div className="lg:col-span-3 space-y-4">
          <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-4 space-y-3">
            <h3 className="text-sm font-semibold text-slate-200">3. Live Accounts (SQLite)</h3>
            <div className="space-y-2">
              {state.directory?.map((u) => {
                const escalated = u.username === 'alice' && u.role !== 'customer';
                return (
                  <div
                    key={u.username}
                    className={`rounded-lg border p-2.5 text-xs ${
                      escalated
                        ? 'border-rose-500/60 bg-rose-950/40'
                        : 'border-slate-800 bg-slate-950/70'
                    }`}
                  >
                    <div className="flex items-center justify-between font-semibold">
                      <span className="font-mono text-slate-200">{u.username}</span>
                      <span
                        className={`rounded px-1.5 py-0.5 text-[10px] uppercase font-mono ${
                          u.role === 'admin'
                            ? 'bg-rose-500/20 text-rose-300'
                            : 'bg-sky-500/20 text-sky-300'
                        }`}
                      >
                        {u.role}
                      </span>
                    </div>
                    <div className="text-slate-400 mt-0.5 truncate">{u.email}</div>
                  </div>
                );
              })}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
