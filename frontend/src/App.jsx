import { useEffect, useState } from "react";
import { AnimatePresence, motion } from "framer-motion";
import { BrainCircuit, Sparkles } from "lucide-react";

import UploadZone from "./components/UploadZone.jsx";
import JobDescriptionInput from "./components/JobDescriptionInput.jsx";
import ResultsDashboard from "./components/ResultsDashboard.jsx";
import LoadingOverlay from "./components/LoadingOverlay.jsx";
import {
  checkHealth,
  errorMessage,
  fetchSampleJob,
  screenResumes,
} from "./api.js";

const MAX_FILES = 12;
const MAX_BYTES = 10 * 1024 * 1024;

export default function App() {
  const [files, setFiles] = useState([]);
  const [jobDescription, setJobDescription] = useState("");
  const [results, setResults] = useState([]);
  const [hasScreened, setHasScreened] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [backendUp, setBackendUp] = useState(false);

  // On mount: probe the backend and pre-fill the sample job description.
  useEffect(() => {
    checkHealth()
      .then(() => setBackendUp(true))
      .catch(() => setBackendUp(false));

    fetchSampleJob()
      .then((res) => setJobDescription(res.data.job_description))
      .catch(() => {
        /* backend not up yet - the user can still type a JD */
      });
  }, []);

  const acceptFiles = (incoming) => {
    const rejected = [];
    const accepted = [];

    for (const file of incoming) {
      const isPdf =
        file.type === "application/pdf" || file.name.toLowerCase().endsWith(".pdf");
      if (!isPdf) {
        rejected.push(`${file.name} (not a PDF)`);
        continue;
      }
      if (file.size > MAX_BYTES) {
        rejected.push(`${file.name} (over 10 MB)`);
        continue;
      }
      accepted.push(file);
    }

    setFiles((prev) => {
      const seen = new Set(prev.map((f) => `${f.name}:${f.size}`));
      const merged = [...prev];
      for (const file of accepted) {
        const key = `${file.name}:${file.size}`;
        if (!seen.has(key)) merged.push(file);
      }
      return merged.slice(0, MAX_FILES);
    });

    if (rejected.length) {
      setError(`Skipped: ${rejected.join(", ")}`);
    } else {
      setError(null);
    }
  };

  const removeFile = (file) => {
    setFiles((prev) => prev.filter((f) => f !== file));
  };

  const loadSample = async () => {
    try {
      const res = await fetchSampleJob();
      setJobDescription(res.data.job_description);
    } catch (err) {
      setError(errorMessage(err));
    }
  };

  const handleScreen = async () => {
    setError(null);

    if (!files.length) {
      setError("Please add at least one PDF resume.");
      return;
    }
    if (!jobDescription.trim()) {
      setError("Please paste a job description (or load the sample).");
      return;
    }

    setLoading(true);
    setResults([]);
    try {
      const { data } = await screenResumes(files, jobDescription);
      setResults(data.results);
      setHasScreened(true);
    } catch (err) {
      setError(errorMessage(err));
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="app-glow min-h-full">
      {/* Header */}
      <header className="sticky top-0 z-30 border-b border-line bg-ink/70 backdrop-blur">
        <div className="mx-auto flex max-w-7xl items-center justify-between px-6 py-4">
          <div className="flex items-center gap-3">
            <div className="grid h-11 w-11 place-items-center rounded-xl bg-gradient-to-br from-indigo-500 to-cyan-400 shadow-lg shadow-indigo-500/30">
              <BrainCircuit className="h-6 w-6 text-white" />
            </div>
            <div>
              <h1 className="text-lg font-semibold text-white">
                Resume Screening Automation
              </h1>
              <p className="text-xs text-slate-400">
                NLP-powered candidate matching
              </p>
            </div>
          </div>

          <div
            className={`flex items-center gap-2 rounded-full border px-3 py-1.5 text-xs font-medium ${
              backendUp
                ? "border-emerald-500/30 bg-emerald-500/10 text-emerald-300"
                : "border-rose-500/30 bg-rose-500/10 text-rose-300"
            }`}
          >
            <span
              className={`h-2 w-2 rounded-full ${
                backendUp ? "bg-emerald-400" : "bg-rose-400"
              } animate-pulse`}
            />
            {backendUp ? "Backend online" : "Backend offline"}
          </div>
        </div>
      </header>

      {/* Body */}
      <main className="mx-auto max-w-7xl px-6 py-8">
        <div className="grid gap-6 lg:grid-cols-12">
          {/* Left: inputs */}
          <section className="space-y-6 lg:col-span-5">
            <div className="rounded-2xl border border-line bg-surface/40 p-4">
              <UploadZone
                files={files}
                onAdd={acceptFiles}
                onRemove={removeFile}
                disabled={loading}
              />
            </div>

            <JobDescriptionInput
              value={jobDescription}
              onChange={setJobDescription}
              onLoadSample={loadSample}
              disabled={loading}
            />

            <motion.button
              type="button"
              onClick={handleScreen}
              disabled={loading}
              whileHover={loading ? undefined : { scale: 1.01 }}
              whileTap={loading ? undefined : { scale: 0.98 }}
              className="flex w-full items-center justify-center gap-2 rounded-xl bg-gradient-to-r from-indigo-500 to-cyan-500 px-5 py-3.5 text-sm font-semibold text-white shadow-lg shadow-indigo-500/25 transition-opacity hover:opacity-95 disabled:cursor-not-allowed disabled:opacity-50"
            >
              <Sparkles className="h-4 w-4" />
              {loading ? "Screening…" : "Screen resumes"}
            </motion.button>

            <AnimatePresence>
              {error && (
                <motion.div
                  initial={{ opacity: 0, y: -6 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0, y: -6 }}
                  className="rounded-xl border border-rose-500/30 bg-rose-500/10 px-4 py-3 text-sm text-rose-200"
                >
                  {error}
                </motion.div>
              )}
            </AnimatePresence>
          </section>

          {/* Right: results */}
          <section className="lg:col-span-7">
            <ResultsDashboard
              results={results}
              hasScreened={hasScreened}
              loading={loading}
            />
          </section>
        </div>
      </main>

      <footer className="mx-auto max-w-7xl px-6 pb-8 pt-2 text-center text-xs text-slate-600">
        TF-IDF + skill-overlap scoring · spaCy skill extraction · FastAPI + React
      </footer>

      <AnimatePresence>{loading && <LoadingOverlay />}</AnimatePresence>
    </div>
  );
}
