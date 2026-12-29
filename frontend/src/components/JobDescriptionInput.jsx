import { motion } from "framer-motion";
import { Eraser, FileText, Wand2 } from "lucide-react";

/**
 * Job description textarea with a live character count and a
 * "load sample" convenience button.
 */
export default function JobDescriptionInput({ value, onChange, onLoadSample, disabled }) {
  return (
    <div className="rounded-2xl border border-line bg-surface/40 p-4">
      <div className="mb-2 flex items-center justify-between">
        <label
          htmlFor="job-description"
          className="flex items-center gap-2 text-sm font-semibold text-slate-200"
        >
          <FileText className="h-4 w-4 text-indigo-300" />
          Job description
        </label>
        <div className="flex items-center gap-2">
          <motion.button
            type="button"
            whileTap={{ scale: 0.95 }}
            onClick={onLoadSample}
            disabled={disabled}
            className="flex items-center gap-1.5 rounded-lg border border-indigo-500/30 bg-indigo-500/10 px-2.5 py-1 text-xs font-medium text-indigo-300 transition-colors hover:bg-indigo-500/20 disabled:opacity-50"
          >
            <Wand2 className="h-3.5 w-3.5" />
            Load sample JD
          </motion.button>
          {value && (
            <button
              type="button"
              onClick={() => onChange("")}
              disabled={disabled}
              className="flex items-center gap-1 rounded-lg border border-line px-2.5 py-1 text-xs font-medium text-slate-400 transition-colors hover:bg-white/5 hover:text-slate-200 disabled:opacity-50"
            >
              <Eraser className="h-3.5 w-3.5" />
              Clear
            </button>
          )}
        </div>
      </div>

      <textarea
        id="job-description"
        value={value}
        onChange={(e) => onChange(e.target.value)}
        disabled={disabled}
        rows={9}
        placeholder="Paste the job description here — requirements, responsibilities, preferred skills…"
        className="w-full resize-y rounded-xl border border-line bg-ink/60 p-3 text-sm leading-relaxed text-slate-200 placeholder:text-slate-600 focus:border-indigo-500/60 focus:outline-none focus:ring-2 focus:ring-indigo-500/20 disabled:opacity-60"
      />

      <div className="mt-1.5 text-right text-xs text-slate-500">
        {value.length.toLocaleString()} characters
      </div>
    </div>
  );
}
