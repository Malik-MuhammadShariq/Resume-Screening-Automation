"""Resume <-> job-description matching.

Default strategy (lightweight, offline, explainable):
    1. Normalise both texts (lowercase, strip punctuation, drop stopwords).
    2. TF-IDF vectorise with 1-2 grams and compute cosine similarity.
    3. Extract skills from both texts and compute a Jaccard skill-overlap.
    4. Blend the two signals into a 0-100 score, plus a human-readable
       reasoning string that names matched and missing skills.

Optional upgrade (BERT):
    Sentence-transformers captures *semantic* similarity ("built predictive
    models" ~ "machine learning") rather than lexical overlap. It is slower and
    needs a model download, so it is provided below as a drop-in replacement
    for ``_tfidf_similarity`` and is disabled by default. Uncomment the import
    and the ``_bert_similarity`` branch, and add the deps in requirements.txt.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from sklearn.feature_extraction import text as sklearn_text
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# --- Optional BERT upgrade -------------------------------------------------
# from sentence_transformers import SentenceTransformer
# _BERT_MODEL = None  # lazy-loaded singleton
#
# def _get_bert_model():
#     global _BERT_MODEL
#     if _BERT_MODEL is None:
#         _BERT_MODEL = SentenceTransformer("all-MiniLM-L6-v2")
#     return _BERT_MODEL
#
# def _bert_similarity(a: str, b: str) -> float:
#     """Cosine similarity of BERT sentence embeddings, in [0, 1]."""
#     model = _get_bert_model()
#     emb_a, emb_b = model.encode([a, b], convert_to_numpy=True, show_progress_bar=False)
#     return float(cosine_similarity([emb_a], [emb_b])[0][0])
# ---------------------------------------------------------------------------

# Keep '+', '#' and '/' so that skills like C++, C# and CI/CD survive cleaning.
_NON_ALNUM = re.compile(r"[^a-z0-9+#/\s]")
_STOPWORDS = set(sklearn_text.ENGLISH_STOP_WORDS)


@dataclass
class MatchResult:
    """Structured output of a single resume <-> job comparison."""

    score: float                      # blended 0-100 match score
    tfidf_score: float                # lexical similarity component (0-100)
    skill_score: float                # skill-overlap component (0-100)
    matched_skills: list[str] = field(default_factory=list)
    missing_skills: list[str] = field(default_factory=list)
    reasoning: str = ""


def normalize(text: str) -> str:
    """Lowercase, strip punctuation and remove English stopwords."""
    text = (text or "").lower()
    text = _NON_ALNUM.sub(" ", text)
    tokens = [t for t in text.split() if len(t) > 1 and t not in _STOPWORDS]
    return " ".join(tokens)


def _jaccard(a: set[str], b: set[str]) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def _tfidf_similarity(resume_norm: str, job_norm: str) -> float:
    """Cosine similarity of TF-IDF vectors, in [0, 1]."""
    vectorizer = TfidfVectorizer(ngram_range=(1, 2), min_df=1, max_features=5000)
    try:
        matrix = vectorizer.fit_transform([resume_norm, job_norm])
    except ValueError:  # e.g. vocabulary empty after stopword removal
        return 0.0
    if matrix.shape[1] == 0:
        return 0.0
    return float(cosine_similarity(matrix[0:1], matrix[1:2])[0][0])


def _build_reasoning(
    score: float,
    tfidf_score: float,
    matched: list[str],
    missing: list[str],
    used_skills: bool,
) -> str:
    if not matched and not used_skills:
        return (
            f"Semantic similarity is {tfidf_score:.0f}%, but no lexicon skills were "
            "detected in both documents, so the score relies on wording overlap alone."
        )

    parts: list[str] = []
    if matched:
        shown = ", ".join(matched[:8]) + ("…" if len(matched) > 8 else "")
        parts.append(f"{len(matched)} skill(s) matched: {shown}.")
    else:
        parts.append("No required skills from the job description were detected.")

    if missing:
        shown = ", ".join(missing[:6]) + ("…" if len(missing) > 6 else "")
        parts.append(f"{len(missing)} required skill(s) missing: {shown}.")

    parts.append(f"Lexical similarity {tfidf_score:.0f}%")
    if used_skills:
        parts.append(f"skill overlap contributes to an overall score of {score:.0f}%.")
    else:
        parts.append("overall score.")
    return " ".join(parts)


def match_resume_to_job(
    resume_text: str,
    job_description: str,
    skill_extractor,
    *,
    tfidf_weight: float = 0.6,
    skill_weight: float = 0.4,
) -> MatchResult:
    """Score how well a resume matches a job description.

    Args:
        resume_text: Extracted resume text.
        job_description: Free-text job description.
        skill_extractor: A ``SkillExtractor`` instance.
        tfidf_weight: Weight of the lexical component when skills are present.
        skill_weight: Weight of the skill-overlap component when skills are present.

    Returns:
        A ``MatchResult`` with a 0-100 ``score`` and explanatory fields.
    """
    resume_norm = normalize(resume_text)
    job_norm = normalize(job_description)

    if not resume_norm or not job_norm:
        return MatchResult(
            score=0.0,
            tfidf_score=0.0,
            skill_score=0.0,
            reasoning="Not enough text to compare the resume and job description.",
        )

    # --- Semantic / lexical similarity ---
    # Uncomment the next line to use BERT instead of TF-IDF:
    # similarity = _bert_similarity(resume_text, job_description)
    similarity = _tfidf_similarity(resume_norm, job_norm)
    tfidf_score = round(similarity * 100, 1)

    # --- Skill overlap ---
    resume_skills = set(skill_extractor.extract(resume_text))
    job_skills = set(skill_extractor.extract(job_description))
    matched = sorted(resume_skills & job_skills)
    missing = sorted(job_skills - resume_skills)

    if resume_skills and job_skills:
        skill_score = round(_jaccard(resume_skills, job_skills) * 100, 1)
        score = round(tfidf_weight * tfidf_score + skill_weight * skill_score, 1)
        used_skills = True
    else:
        # Nothing to compare on the skill axis -> fall back to lexical only.
        skill_score = 0.0
        score = tfidf_score
        used_skills = False

    return MatchResult(
        score=score,
        tfidf_score=tfidf_score,
        skill_score=skill_score,
        matched_skills=matched,
        missing_skills=missing,
        reasoning=_build_reasoning(score, tfidf_score, matched, missing, used_skills),
    )
