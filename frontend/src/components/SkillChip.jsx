import { motion } from "framer-motion";

const TONES = {
  matched: "border-emerald-500/30 bg-emerald-500/10 text-emerald-300",
  missing: "border-rose-500/30 bg-rose-500/10 text-rose-300",
  neutral: "border-line bg-surface/40 text-slate-300",
};

/**
 * A single animated skill tag.
 * tone: "matched" | "missing" | "neutral"
 */
export default function SkillChip({ label, tone = "neutral", index = 0 }) {
  return (
    <motion.span
      layout
      initial={{ opacity: 0, scale: 0.7 }}
      animate={{ opacity: 1, scale: 1 }}
      exit={{ opacity: 0, scale: 0.7 }}
      transition={{ duration: 0.22, delay: Math.min(index * 0.03, 0.45) }}
      className={`inline-flex items-center rounded-full border px-2.5 py-1 text-xs font-medium ${TONES[tone]}`}
    >
      {label}
    </motion.span>
  );
}
