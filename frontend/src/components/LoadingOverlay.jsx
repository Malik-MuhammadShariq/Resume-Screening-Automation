import { motion } from "framer-motion";
import Lottie from "lottie-react";
import animationData from "../lottie/loader.json";

/**
 * Full-screen processing overlay. Uses a Lottie animation (inline JSON, so no
 * network fetch) layered over a soft pulsing glow.
 */
export default function LoadingOverlay() {
  return (
    <motion.div
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      exit={{ opacity: 0 }}
      className="fixed inset-0 z-50 grid place-items-center bg-ink/80 backdrop-blur-sm"
    >
      <div className="flex flex-col items-center gap-6">
        <div className="relative grid h-28 w-28 place-items-center">
          {/* soft glow */}
          <motion.div
            className="absolute inset-0 rounded-full bg-indigo-500/20 blur-xl"
            animate={{ scale: [1, 1.25, 1], opacity: [0.5, 0.9, 0.5] }}
            transition={{ duration: 2, repeat: Infinity, ease: "easeInOut" }}
          />
          <Lottie
            animationData={animationData}
            loop
            autoplay
            style={{ width: 96, height: 96, position: "relative" }}
          />
        </div>
        <div className="text-center">
          <p className="text-sm font-semibold text-slate-100">Screening resumes…</p>
          <p className="mt-1 text-xs text-slate-400">
            Extracting text · detecting skills · scoring matches
          </p>
        </div>
      </div>
    </motion.div>
  );
}
