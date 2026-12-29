import { AnimatePresence, motion } from "framer-motion";
import { ClipboardList, SearchX } from "lucide-react";
import ResumeCard from "./ResumeCard.jsx";

/**
 * Ranked list of screening results, with empty / no-match states.
 */
export default function ResultsDashboard({ results, hasScreened, loading }) {
  if (loading) return null; // the full-screen overlay covers this

  if (!hasScreened) {
    return (
      <div className="grid h-full min-h-[24rem] place-items-center rounded-2xl border border-dashed border-line bg-surface/20 p-8 text-center">
        <div>
          <div className="mx-auto grid h-14 w-14 place-items-center rounded-2xl bg-surface/60">
            <ClipboardList className="h-7 w-7 text-slate-500" />
          </div>
          <p className="mt-4 text-sm font-medium text-slate-300">No results yet</p>
          <p className="mx-auto mt-1 max-w-xs text-xs text-slate-500">
            Add one or more PDF resumes, paste a job description, then press
            <span className="text-slate-300"> Screen resumes</span>.
          </p>
        </div>
      </div>
    );
  }

  if (!results.length) {
    return (
      <div className="grid min-h-[24rem] place-items-center rounded-2xl border border-line bg-surface/30 p-8 text-center">
        <div>
          <SearchX className="mx-auto h-10 w-10 text-slate-600" />
          <p className="mt-3 text-sm text-slate-400">No resumes to display.</p>
        </div>
      </div>
    );
  }

  return (
    <div>
      <div className="mb-4 flex items-center justify-between">
        <h2 className="text-sm font-semibold uppercase tracking-wide text-slate-300">
          Ranked candidates
        </h2>
        <span className="rounded-full border border-line bg-surface/60 px-3 py-1 text-xs font-medium text-slate-400">
          {results.length} resume{results.length === 1 ? "" : "s"}
        </span>
      </div>

      <div className="space-y-4">
        <AnimatePresence mode="popLayout">
          {results.map((result, i) => (
            <ResumeCard key={`${result.filename}-${i}`} result={result} index={i} />
          ))}
        </AnimatePresence>
      </div>
    </div>
  );
}
