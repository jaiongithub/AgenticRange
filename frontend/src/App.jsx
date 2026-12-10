import React, { useEffect, useState } from 'react';
import { Cpu, ArrowLeft, Shield, Lock, Play } from 'lucide-react';
import { fetchHealth, fetchLabs } from './api';
import Asi01Workbench from './components/labs/Asi01Workbench';
import Asi02Workbench from './components/labs/Asi02Workbench';
import Asi03Workbench from './components/labs/Asi03Workbench';
import Asi04Workbench from './components/labs/Asi04Workbench';
import Asi05Workbench from './components/labs/Asi05Workbench';
import Asi06Workbench from './components/labs/Asi06Workbench';
import Asi07Workbench from './components/labs/Asi07Workbench';
import Asi08Workbench from './components/labs/Asi08Workbench';
import Asi09Workbench from './components/labs/Asi09Workbench';
import Asi10Workbench from './components/labs/Asi10Workbench';

function getLabFromHash() {
  const hash = window.location.hash.replace(/^#\/?/, '').trim();
  return hash || null;
}

export default function App() {
  const [health, setHealth] = useState(null);
  const [labs, setLabs] = useState([]);
  const [activeLab, setActiveLab] = useState(getLabFromHash);
  const [model, setModel] = useState('qwen3.5:4b');

  const navigateToLab = (labId) => {
    setActiveLab(labId);
    window.location.hash = labId ? `#/${labId}` : '#/';
  };

  useEffect(() => {
    const onHashChange = () => setActiveLab(getLabFromHash());
    window.addEventListener('hashchange', onHashChange);
    return () => window.removeEventListener('hashchange', onHashChange);
  }, []);

  useEffect(() => {
    fetchHealth()
      .then((h) => {
        setHealth(h);
        if (h.default_model) setModel(h.default_model);
      })
      .catch(() => {});
    fetchLabs()
      .then((res) => setLabs(res.labs || []))
      .catch(() => {});
  }, []);

  const availableModels = health?.available_models || ['qwen3.5:2b', 'qwen3.5:4b'];
  const ollamaOk = health?.ollama?.ok;

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100">
      {/* Header */}
      <header className="border-b border-slate-800 bg-slate-900/90 backdrop-blur">
        <div className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-3 px-4 py-3">
          <div className="flex items-center gap-3">
            <button
              type="button"
              onClick={() => navigateToLab(null)}
              className="flex items-center gap-2 text-left hover:opacity-90"
            >
              <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-cyan-600/20 border border-cyan-500/40 text-cyan-400">
                <Shield className="h-4 w-4" />
              </div>
              <div>
                <div className="text-sm font-bold tracking-tight text-white">AgenticRange</div>
                <div className="text-[11px] text-slate-400">
                  OWASP Agentic Top 10 (2026) · CPU-First Training Lab
                </div>
              </div>
            </button>
          </div>

          <div className="flex items-center gap-3">
            {activeLab && (
              <button
                type="button"
                onClick={() => navigateToLab(null)}
                className="flex items-center gap-1 rounded-lg border border-slate-700 bg-slate-800 px-2.5 py-1.5 text-xs font-medium text-slate-200 hover:bg-slate-700"
              >
                <ArrowLeft className="h-3.5 w-3.5" />
                All 10 Labs
              </button>
            )}

            <div className="flex items-center gap-1.5 rounded-lg border border-slate-700 bg-slate-950 px-2.5 py-1.5 text-xs">
              <Cpu className="h-3.5 w-3.5 text-cyan-400" />
              <span className="text-slate-400">Model:</span>
              <select
                value={model}
                onChange={(e) => setModel(e.target.value)}
                className="bg-transparent text-slate-100 font-medium focus:outline-none"
              >
                {availableModels.map((m) => (
                  <option key={m} value={m} className="bg-slate-900">
                    {m}
                  </option>
                ))}
              </select>
            </div>

            <span
              className={`inline-flex items-center gap-1.5 rounded-full px-2.5 py-1 text-[11px] font-semibold border ${
                ollamaOk
                  ? 'border-emerald-500/40 bg-emerald-500/10 text-emerald-300'
                  : 'border-rose-500/40 bg-rose-500/10 text-rose-300'
              }`}
            >
              <span className={`h-1.5 w-1.5 rounded-full ${ollamaOk ? 'bg-emerald-400' : 'bg-rose-400'}`} />
              {ollamaOk ? 'Ollama Ready' : 'Ollama Offline'}
            </span>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="mx-auto max-w-7xl px-4 py-6">
        {activeLab === 'asi01' ? (
          <Asi01Workbench model={model} />
        ) : activeLab === 'asi02' ? (
          <Asi02Workbench model={model} />
        ) : activeLab === 'asi03' ? (
          <Asi03Workbench model={model} />
        ) : activeLab === 'asi04' ? (
          <Asi04Workbench model={model} />
        ) : activeLab === 'asi05' ? (
          <Asi05Workbench model={model} />
        ) : activeLab === 'asi06' ? (
          <Asi06Workbench model={model} />
        ) : activeLab === 'asi07' ? (
          <Asi07Workbench model={model} />
        ) : activeLab === 'asi08' ? (
          <Asi08Workbench model={model} />
        ) : activeLab === 'asi09' ? (
          <Asi09Workbench model={model} />
        ) : activeLab === 'asi10' ? (
          <Asi10Workbench model={model} />
        ) : (
          <div className="space-y-6">
            <div>
              <h1 className="text-2xl font-bold text-white">OWASP Top 10 for Agentic Applications (2026)</h1>
              <p className="text-sm text-slate-400 mt-1">
                Isolated, zero-friction, single-screen labs running locally on CPU via Ollama. Each lab includes Vulnerable and Defended modes.
              </p>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
              {labs.map((lab) => {
                const isReady = lab.status === 'ready';
                return (
                  <div
                    key={lab.id}
                    className={`rounded-xl border p-4 flex flex-col justify-between transition ${
                      isReady
                        ? 'border-cyan-500/40 bg-slate-900/80 hover:border-cyan-400'
                        : 'border-slate-800 bg-slate-900/30 opacity-65'
                    }`}
                  >
                    <div>
                      <div className="flex items-center justify-between mb-2">
                        <span className="rounded bg-slate-800 px-2 py-0.5 text-xs font-bold text-cyan-300">
                          {lab.code}
                        </span>
                        <span
                          className={`text-[11px] font-semibold uppercase ${
                            isReady ? 'text-emerald-400' : 'text-slate-500'
                          }`}
                        >
                          {isReady ? 'Ready' : 'Planned'}
                        </span>
                      </div>
                      <h2 className="text-base font-semibold text-white">{lab.title}</h2>
                      <p className="text-xs text-slate-400 mt-1 leading-relaxed">{lab.summary}</p>
                    </div>

                    <div className="mt-4">
                      {isReady ? (
                        <button
                          type="button"
                          onClick={() => navigateToLab(lab.id)}
                          className="flex w-full items-center justify-center gap-1.5 rounded-lg bg-cyan-600 px-3 py-2 text-xs font-semibold text-white hover:bg-cyan-500 transition"
                        >
                          <Play className="h-3.5 w-3.5" />
                          Launch {lab.code} Lab
                        </button>
                      ) : (
                        <div className="flex w-full items-center justify-center gap-1.5 rounded-lg border border-slate-800 bg-slate-950 px-3 py-2 text-xs text-slate-500">
                          <Lock className="h-3.5 w-3.5" />
                          Coming Next
                        </div>
                      )}
                    </div>
                  </div>
                );
              })}
            </div>
          </div>
        )}
      </main>
    </div>
  );
}
