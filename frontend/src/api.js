import axios from "axios";

// Base URL of the FastAPI backend. Override with VITE_API_URL if needed.
const baseURL = import.meta.env.VITE_API_URL || "http://localhost:8000";

const api = axios.create({
  baseURL,
  timeout: 120000, // screening a batch can take a few seconds
});

/** Backend liveness probe. */
export const checkHealth = () => api.get("/api/health");

/** Fetch the bundled sample job description. */
export const fetchSampleJob = () => api.get("/api/sample-job");

/** Extract text from a single PDF File. */
export const extractText = (file) => {
  const form = new FormData();
  form.append("file", file);
  return api.post("/api/extract-text", form);
};

/** Extract skills from raw text. */
export const extractSkills = (text) => api.post("/api/extract-skills", { text });

/** Score one resume against a job description. */
export const matchResume = (resumeText, jobDescription) =>
  api.post("/api/match-resume", {
    resume_text: resumeText,
    job_description: jobDescription,
  });

/** Screen a batch of PDFs against a job description; returns ranked results. */
export const screenResumes = (files, jobDescription) => {
  const form = new FormData();
  form.append("job_description", jobDescription);
  files.forEach((file) => form.append("files", file));
  return api.post("/api/screen-resumes", form);
};

/** Normalise any axios/network error into a user-friendly message. */
export function errorMessage(err) {
  if (err?.response) {
    const detail = err.response.data?.detail;
    if (typeof detail === "string") return detail;
    if (Array.isArray(detail) && detail.length) {
      return detail.map((d) => d?.msg || JSON.stringify(d)).join(", ");
    }
    return `Server error (${err.response.status}).`;
  }
  if (err?.code === "ERR_NETWORK" || err?.code === "ECONNABORTED") {
    return "Cannot reach the backend. Make sure it is running at " + baseURL;
  }
  return err?.message || "Something went wrong.";
}
