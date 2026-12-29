"""NLP pipeline package for the Resume Screening Automation app.

Modules:
    extractor  - PDF -> plain text
    skills     - free text -> canonical technical skills
    matcher    - resume text + job description -> match score and reasoning
"""

from nlp.extractor import PDFExtractionError, extract_text_from_bytes
from nlp.matcher import MatchResult, match_resume_to_job
from nlp.skills import SKILL_LEXICON, SkillExtractor

__all__ = [
    "PDFExtractionError",
    "extract_text_from_bytes",
    "MatchResult",
    "match_resume_to_job",
    "SKILL_LEXICON",
    "SkillExtractor",
]
