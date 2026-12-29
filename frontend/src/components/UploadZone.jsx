import { useRef, useState } from "react";
import { AnimatePresence, motion } from "framer-motion";
import { FileText, UploadCloud, X } from "lucide-react";

function formatSize(bytes) {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
}

/**
 * Drag-and-drop multi-PDF zone built with native browser events
 * (no extra dependency). `onAdd` receives an array of File objects.
 */
export default function UploadZone({ files, onAdd, onRemove, disabled = false }) {
  const [dragActive, setDragActive] = useState(false);
  const inputRef = useRef(null);

  const handleFiles = (fileList) => {
    if (fileList?.length) onAdd(Array.from(fileList));
  };

  return (
    <div>
      <motion.div
        onDragOver={(e) => {
          e.preventDefault();
          setDragActive(true);
        }}
        onDragLeave={(e) => {
          e.preventDefault();
          setDragActive(false);
        }}
        onDrop={(e) => {
          e.preventDefault();
          setDragActive(false);
          handleFiles(e.dataTransfer.files);
        }}
        onClick={() => !disabled && inputRef.current?.click()}
        whileHover={disabled ? undefined : { scale: 1.01 }}
        className={`cursor-pointer rounded-2xl border-2 border-dashed p-6 text-center transition-colors ${
          dragActive
            ? "border-teal-400 bg-teal-400/10"
            : "border-line bg-surface/40 hover:border-teal-400/50 hover:bg-surface/70"
        } ${disabled ? "opacity-60 cursor-not-allowed" : ""}`}
      >
        <input
          ref={inputRef}
          type="file"
          accept=".pdf,application/pdf"
          multiple
          className="hidden"
          onChange={(e) => {
            handleFiles(e.target.files);
            e.target.value = ""; // allow re-selecting the same file
          }}
        />
        <div className="mx-auto grid h-12 w-12 place-items-center rounded-xl bg-gradient-to-br from-indigo-500/20 to-cyan-400/20">
          <UploadCloud className="h-6 w-6 text-indigo-300" />
        </div>
        <p className="mt-3 text-sm font-medium text-slate-200">
          Drag & drop PDF resumes here
        </p>
        <p className="mt-1 text-xs text-slate-400">
          or <span className="text-indigo-300 underline underline-offset-2">browse files</span> ·
          up to 12 · 10 MB each
        </p>
      </motion.div>

      <div className="mt-3 space-y-2">
        <AnimatePresence initial={false}>
          {files.map((file, i) => {
            const key = `${file.name}-${file.size}`;
            return (
              <motion.div
                key={key}
                layout
                initial={{ opacity: 0, x: -12 }}
                animate={{ opacity: 1, x: 0 }}
                exit={{ opacity: 0, x: 12 }}
                transition={{ duration: 0.2, delay: Math.min(i * 0.03, 0.3) }}
                className="flex items-center gap-3 rounded-xl border border-line bg-surface/60 px-3 py-2"
              >
                <FileText className="h-4 w-4 shrink-0 text-indigo-300" />
                <span className="min-w-0 flex-1 truncate text-sm text-slate-200">
                  {file.name}
                </span>
                <span className="text-xs text-slate-500">{formatSize(file.size)}</span>
                <button
                  type="button"
                  onClick={() => onRemove(file)}
                  className="rounded-md p-1 text-slate-500 transition-colors hover:bg-teal-400/10 hover:text-rose-300"
                  aria-label={`Remove ${file.name}`}
                >
                  <X className="h-4 w-4" />
                </button>
              </motion.div>
            );
          })}
        </AnimatePresence>
      </div>
    </div>
  );
}
