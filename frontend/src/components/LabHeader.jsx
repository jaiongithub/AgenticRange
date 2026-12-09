import React from 'react';
import {
  CheckCircle2,
  RotateCcw,
  ShieldCheck,
  ShieldOff,
  Target,
} from 'lucide-react';

export default function LabHeader({
  code,
  title,
  subtitle,
  mode,
  setMode,
  onReset,
  completed,
  objectiveContent,
  completedContent,
}) {
  return (
    <div className="space-y-4">
      {/* Banner 1: Title, Completion Pill, Mode Toggle, Reset */}
      <div className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-slate-800 bg-slate-900/80 p-4">
        <div>
          <div className="flex flex-wrap items-center gap-2">
            <span className="rounded bg-amber-500/20 px-2 py-0.5 text-xs font-bold text-amber-300 border border-amber-500/30">
              {code}
            </span>
            <h2 className="text-lg font-bold text-white">{title}</h2>
            {completed && (
              <span className="inline-flex items-center gap-1.5 rounded-full border border-emerald-400 bg-emerald-500/20 px-3 py-0.5 text-xs font-bold text-emerald-300 shadow-[0_0_18px_rgba(16,185,129,0.55)] animate-pulse">
                <CheckCircle2 className="h-3.5 w-3.5 text-emerald-400" />
                Attack Path Completed
              </span>
            )}
          </div>
          <p className="text-xs text-slate-400 mt-1">{subtitle}</p>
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
            onClick={onReset}
            className="flex items-center gap-1.5 rounded-lg border border-slate-700 bg-slate-800 px-3 py-2 text-xs font-semibold text-slate-200 hover:bg-slate-700 transition"
          >
            <RotateCcw className="h-3.5 w-3.5" />
            Reset Lab
          </button>
        </div>
      </div>

      {/* Banner 2: Mission Objective / Glowing Lab Complete */}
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
            {completed ? completedContent : objectiveContent}
          </div>
        </div>
      </div>
    </div>
  );
}
