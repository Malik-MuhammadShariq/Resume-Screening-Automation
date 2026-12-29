import { motion } from "framer-motion";
import { AlertTriangle, FileText } from "lucide-react";
import ScoreRing from "./ScoreRing.jsx";
import SkillChip from "./SkillChip.jsx";

/**
 * A single ranked result card.
 * `result` comes from /api/screen-resumes: filename, score, matched_skills,
 * missing_skills, reasoning, and optionally `error`.
 */
export default function ResumeCard({ result, index }) {
  const rank = index + 1;

  // Errored uploads (non-PDF, encrypted, scan) get a distinct, muted card.
  if (result.error) {
    return (
      <motion.div
        layout
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.4, delay: index * 0.06 }}
        className="rounded-2xl border border-rose-500/20 bg-rose-500/5 p-5"
      >
        <div className="flex items-start gap-3">
          <AlertTriangle className="mt-0.5 h-5 w-5 shrink-0 text-rose-300" />
          <div className="min-w-0">
            <h3 className="truncate text-base font-semibold text-slate-200">
              {result.filename}
            </h3>
            <p className="mt-1 text-sm text-rose-300/90">{result.error}</p>
          </div>
        </div>
      </motion.div>
    );
  }

  return (
    <motion.div
      layout
      initial={{ opacity: 0, y: 24 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.45, delay: index * 0.08, ease: "easeOut" }}
      whileHover={{ y: -4, scale: 1.01 }}
      className="rounded-2xl border border-line bg-surface/60 p-5 shadow-xl shadow-black/20 backdrop-blur"
    >
      <div className="flex items-start gap-4">
        {/* Rank badge */}
        <div className="hidden sm:grid h-10 w-10 shrink-0 place-items-center rounded-xl bg-gradient-to-br from-indigo-500/25 to-cyan-400/15 text-sm font-bold text-indigo-200">
          #{rank}
        </div>

        <div className="min-w-0 flex-1">
          <div className="flex items-center gap-2">
            <FileText className="h-4 w-4 shrink-0 text-slate-500" />
            <h3 className="truncate text-base font-semibold text-white">
              {result.filename}
            </h3>
          </div>

          <div className="mt-4 flex flex-wrap items-center gap-5">
            <ScoreRing score={result.score} />

            <div className="min-w-[16rem] flex-1 space-y-3">
              {result.matched_skills?.length > 0 && (
                <div>
                  <p className="mb-1.5 text-[11px] font-semibold uppercase tracking-wide text-emerald-400/80">
                    Matched skills
                  </p>
                  <div className="flex flex-wrap gap-1.5">
                    {result.matched_skills.map((skill, i) => (
                      <SkillChip key={skill} label={skill} tone="matched" index={i} />
                    ))}
                  </div>
                </div>
              )}

              {result.missing_skills?.length > 0 && (
                <div>
                  <p className="mb-1.5 text-[11px] font-semibold uppercase tracking-wide text-rose-400/80">
                    Missing skills
                  </p>
                  <div className="flex flex-wrap gap-1.5">
                    {result.missing_skills.map((skill, i) => (
                      <SkillChip key={skill} label={skill} tone="missing" index={i} />
                    ))}
                  </div>
                </div>
              )}
            </div>
          </div>

          <p className="mt-4 border-t border-line pt-3 text-sm leading-relaxed text-slate-400">
            {result.reasoning}
          </p>
        </div>
      </div>
    </motion.div>
  );
}
