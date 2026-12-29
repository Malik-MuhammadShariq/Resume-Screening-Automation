import { useEffect } from "react";
import { animate, motion, useMotionValue, useTransform } from "framer-motion";

/** Animates a number from 0 to `value` whenever `value` changes. */
function useAnimatedNumber(value) {
  const mv = useMotionValue(0);
  const rounded = useTransform(mv, (v) => `${Math.round(v)}`);
  useEffect(() => {
    const controls = animate(mv, value, { duration: 0.9, ease: "easeOut" });
    return () => controls.stop();
  }, [value, mv]);
  return rounded;
}

function colorFor(score) {
  if (score >= 70) return { stroke: "#34d399", text: "text-emerald-300" }; // emerald-400
  if (score >= 40) return { stroke: "#fbbf24", text: "text-amber-300" }; // amber-400
  return { stroke: "#fb7185", text: "text-rose-300" }; // rose-400
}

/**
 * Circular progress ring with an animated percentage in the centre.
 */
export default function ScoreRing({ score = 0, size = 88, stroke = 8 }) {
  const radius = (size - stroke) / 2;
  const circumference = 2 * Math.PI * radius;
  const offset = circumference * (1 - Math.min(100, Math.max(0, score)) / 100);
  const { stroke: color, text } = colorFor(score);
  const animatedScore = useAnimatedNumber(score);

  return (
    <div className="relative shrink-0" style={{ width: size, height: size }}>
      <svg width={size} height={size} className="-rotate-90">
        {/* track */}
        <circle
          cx={size / 2}
          cy={size / 2}
          r={radius}
          fill="none"
          stroke="#1e3a44"
          strokeWidth={stroke}
        />
        {/* progress */}
        <motion.circle
          cx={size / 2}
          cy={size / 2}
          r={radius}
          fill="none"
          stroke={color}
          strokeWidth={stroke}
          strokeLinecap="round"
          strokeDasharray={circumference}
          initial={{ strokeDashoffset: circumference }}
          animate={{ strokeDashoffset: offset }}
          transition={{ duration: 0.9, ease: "easeOut" }}
        />
      </svg>
      <div className="absolute inset-0 grid place-items-center">
        <div className="text-center leading-none">
          <motion.span className={`text-xl font-bold ${text}`}>
            {animatedScore}
          </motion.span>
          <span className="text-[10px] font-medium text-slate-500">%</span>
        </div>
      </div>
    </div>
  );
}
