# Resume Screening Automation

An end-to-end web app that automates resume filtering: upload PDF resumes, paste a
job description, and get candidates ranked by an NLP match score with extracted
skills and human-readable reasoning.

- **Frontend:** React + Vite, Tailwind CSS v4, Framer Motion, lottie-react, axios, lucide-react
- **Backend:** FastAPI + Uvicorn
- **NLP:** pypdf (text extraction), spaCy (skill extraction), scikit-learn TF-IDF +
  cosine similarity (matching), reportlab (dummy data generation)
- **Matching:** TF-IDF cosine similarity blended with a skill-overlap (Jaccard)
  signal. A BERT (`sentence-transformers`) upgrade path is included, commented out.

```
.
├── backend/
│   ├── main.py                  # FastAPI app + endpoints
│   ├── nlp/
│   │   ├── extractor.py         # PDF -> text (pypdf)
│   │   ├── skills.py            # skill lexicon + spaCy PhraseMatcher
│   │   └── matcher.py           # TF-IDF + skill-overlap scoring
│   ├── generate_dummy_data.py   # 8 PDF resumes + sample job description
│   ├── requirements.txt
│   └── data/                    # generated at runtime
│       ├── resumes/*.pdf
│       └── sample_job_description.txt
└── frontend/
    ├── index.html
    ├── vite.config.js
    ├── package.json
    └── src/
        ├── main.jsx, App.jsx, api.js, index.css
        ├── lottie/loader.json
        └── components/          # UploadZone, JobDescriptionInput,
                                 # ResultsDashboard, ResumeCard,
                                 # ScoreRing, SkillChip, LoadingOverlay
```

## Prerequisites

- **Python 3.11+** (tested on 3.13)
- **Node.js 18+** (tested on 22) and npm

## 1. Backend setup

```bash
cd backend

# create + activate a virtual environment
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS/Linux
source .venv/bin/activate

# install dependencies
pip install -r requirements.txt

# download the spaCy English model (required for skill extraction)
python -m spacy download en_core_web_sm

# generate the dummy resumes + sample job description
python generate_dummy_data.py
```

## 2. Frontend setup

```bash
cd frontend
npm install
```

> **Windows / Git Bash note:** npm scripts spawn `cmd.exe`, which sometimes does
> not inherit Node's directory. If `npm install` or `npm run dev` fails with
> `'node' is not recognized as an internal or external command`, either confirm
> `C:\Program Files\nodejs\` is on the Windows PATH, or run this first in Git
> Bash:
>
> ```bash
> export PATH="/c/Program Files/nodejs:$PATH"
> ```

## 3. Run both servers (two terminals)

Backend (from `backend/`):

```bash
uvicorn main:app --reload --port 8000
# or: python main.py
```

Frontend (from `frontend/`):

```bash
npm run dev
```

Open **http://localhost:5173** in your browser.

The frontend talks to the backend at `http://localhost:8000` (override with a
`VITE_API_URL` environment variable). CORS is enabled for the Vite dev origin.

## 4. Try it

1. Click **Load sample JD** to pre-fill the job description.
2. Drop in the generated resumes from `backend/data/resumes/` (or your own PDFs).
3. Press **Screen resumes** — candidates are ranked with an animated score ring,
   matched/missing skills, and reasoning.

## API reference

| Method | Endpoint | Input | Output |
| --- | --- | --- | --- |
| GET | `/api/health` | — | `{"status": "ok"}` |
| GET | `/api/sample-job` | — | sample job description |
| POST | `/api/extract-text` | multipart `file` (PDF) | `{text, char_count}` |
| POST | `/api/extract-skills` | JSON `{text}` | `{skills, count}` |
| POST | `/api/match-resume` | JSON `{resume_text, job_description}` | `{score, matched_skills, missing_skills, reasoning, ...}` |
| POST | `/api/screen-resumes` | multipart `job_description` + `files[]` | ranked `{results, count}` |

## Notes & design decisions

- **Skill extraction uses a curated lexicon + spaCy `PhraseMatcher`**, not plain
  NER: `en_core_web_sm` has no "skill" entity label, so NER would miss terms like
  "Python" or "React". The lexicon in `backend/nlp/skills.py` is easy to extend.
- **`pypdf` instead of `PyPDF2`** — same API, actively maintained.
- **Scoring** is `0.6 × TF-IDF cosine + 0.4 × skill Jaccard` when skills are found
  in both documents, otherwise it falls back to TF-IDF alone. Tune the weights in
  `match_resume_to_job(...)`.
- **BERT upgrade:** uncomment the `sentence-transformers` import/branch in
  `backend/nlp/matcher.py`, add the commented deps in `requirements.txt`, and
  re-install. Slower and needs a model download, but captures semantic similarity.
- **Error handling:** non-PDF, empty, encrypted, oversized, and scanned (no text)
  files are rejected with clear messages; a bad file in a batch does not abort
  the rest of the screening.
