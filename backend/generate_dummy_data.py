"""Generate dummy intern resumes (PDF) and a sample job description.

Run from the ``backend/`` directory (or anywhere - paths are resolved relative
to this file):

    python generate_dummy_data.py

Outputs:
    backend/data/resumes/*.pdf          8 varied intern resumes
    backend/data/sample_job_description.txt

The resumes are deliberately written to span a range of overlap with the
sample Data Science Intern job description, so the ranking in the UI is
visibly meaningful. Generation is deterministic and idempotent: existing files
are overwritten.

Requires: reportlab (see requirements.txt).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import LETTER
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    HRFlowable,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
)

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
RESUMES_DIR = DATA_DIR / "resumes"
JOB_PATH = DATA_DIR / "sample_job_description.txt"


# ---------------------------------------------------------------------------
# Dummy candidate profiles
# ---------------------------------------------------------------------------
@dataclass
class Candidate:
    name: str
    email: str
    phone: str
    location: str
    university: str
    degree: str
    grad_year: str
    gpa: str
    summary: str
    skills: list[str]
    projects: list[tuple[str, str]] = field(default_factory=list)
    experience: list[tuple[str, str, str]] = field(default_factory=list)  # role, org, desc
    coursework: list[str] = field(default_factory=list)


CANDIDATES: list[Candidate] = [
    # 1. Strong data-science match.
    Candidate(
        name="Priya Sharma",
        email="priya.sharma@university.edu",
        phone="(415) 555-0123",
        location="San Francisco, CA",
        university="Stanford University",
        degree="B.S. in Computer Science, minor in Statistics",
        grad_year="2026",
        gpa="3.86",
        summary=(
            "Data science intern candidate with hands-on experience building machine "
            "learning models in Python. Comfortable across the full analysis stack: "
            "SQL, Pandas, scikit-learn and data storytelling."
        ),
        skills=[
            "Python", "SQL", "Pandas", "NumPy", "scikit-learn", "Matplotlib",
            "Statistics", "Machine Learning", "Git", "Linux", "Excel",
        ],
        projects=[
            ("Churn Prediction Model", "Built a gradient-boosted classifier in scikit-learn to predict customer churn, improving AUC from 0.74 to 0.86."),
            ("Sales Dashboard", "Analyzed 2M+ rows of transaction data with Pandas and built an interactive Tableau dashboard for stakeholders."),
        ],
        experience=[
            ("Data Science Intern", "BrightAnalytics", "Automated weekly reporting in Python and SQL, cutting manual effort by 12 hours per week."),
        ],
        coursework=["Machine Learning", "Statistical Inference", "Databases", "Linear Algebra"],
    ),
    # 2. Strong match plus deep-learning/cloud extras.
    Candidate(
        name="Daniel Chen",
        email="daniel.chen@university.edu",
        phone="(206) 555-0188",
        location="Seattle, WA",
        university="University of Washington",
        degree="M.S. in Data Science",
        grad_year="2025",
        gpa="3.92",
        summary=(
            "Graduate data science intern focused on deep learning and deployed ML "
            "systems. Experienced with PyTorch, cloud infrastructure and the full "
            "model lifecycle from experimentation to production."
        ),
        skills=[
            "Python", "SQL", "PyTorch", "TensorFlow", "Deep Learning", "scikit-learn",
            "Pandas", "AWS", "Docker", "Kubernetes", "CI/CD", "Git", "Machine Learning",
        ],
        projects=[
            ("Image Classifier", "Trained a CNN in PyTorch reaching 94% accuracy and served it with Docker on AWS."),
            ("NLP Sentiment Tool", "Fine-tuned a transformer for sentiment analysis and wired it into a CI/CD pipeline."),
        ],
        experience=[
            ("Machine Learning Intern", "Northwind Labs", "Shipped an inference service on Kubernetes handling 5k requests/day."),
        ],
        coursework=["Deep Learning", "Distributed Systems", "Data Mining", "Cloud Computing"],
    ),
    # 3. Solid analysis/statistics match, lighter on engineering.
    Candidate(
        name="Aisha Khan",
        email="aisha.khan@university.edu",
        phone="(312) 555-0147",
        location="Chicago, IL",
        university="University of Illinois Urbana-Champaign",
        degree="B.S. in Statistics",
        grad_year="2026",
        gpa="3.71",
        summary=(
            "Statistics intern who loves turning messy data into clear decisions. "
            "Strong in R, SQL and experimental design, with solid Python and "
            "visualization skills."
        ),
        skills=[
            "R", "SQL", "Python", "Statistics", "A/B Testing", "Tableau",
            "Excel", "Data Analysis", "Pandas", "Matplotlib",
        ],
        projects=[
            ("A/B Test Framework", "Designed and analyzed a randomized experiment for a campus startup, lifting conversion 8%."),
            ("Public-Health Dataset Study", "Used R and regression modeling to study vaccination trends across counties."),
        ],
        experience=[
            ("Research Assistant", "UIUC Statistics Dept.", "Cleaned and analyzed survey data; produced reproducible R Markdown reports."),
        ],
        coursework=["Regression Analysis", "Probability", "Experimental Design", "R Programming"],
    ),
    # 4. Software-oriented, partial overlap.
    Candidate(
        name="Marcus Johnson",
        email="marcus.johnson@university.edu",
        phone="(512) 555-0161",
        location="Austin, TX",
        university="Texas A&M University",
        degree="B.S. in Computer Science",
        grad_year="2025",
        gpa="3.48",
        summary=(
            "Computer science intern with a backend engineering focus. Strong in "
            "Java and C++, with working knowledge of Python and SQL."
        ),
        skills=[
            "Java", "C++", "Python", "SQL", "Git", "Linux", "Docker", "REST API",
        ],
        projects=[
            ("REST Service", "Built a Java Spring Boot API with PostgreSQL backing a campus event app."),
            ("CLI Tool", "Wrote a C++ log parser processing 1GB/day with sub-second latency."),
        ],
        experience=[
            ("Software Engineering Intern", "DataCore Systems", "Fixed backend bugs and added integration tests in Java."),
        ],
        coursework=["Data Structures", "Algorithms", "Operating Systems", "Databases"],
    ),
    # 5. Junior data analyst, moderate overlap.
    Candidate(
        name="Sofia Rodriguez",
        email="sofia.rodriguez@university.edu",
        phone="(305) 555-0119",
        location="Miami, FL",
        university="University of Miami",
        degree="B.B.A. in Business Analytics",
        grad_year="2026",
        gpa="3.64",
        summary=(
            "Business analytics intern who enjoys building dashboards and ad-hoc "
            "analyses. Proficient in Python, Pandas and Excel, currently growing "
            "machine-learning skills."
        ),
        skills=[
            "Python", "Pandas", "Matplotlib", "Excel", "SQL", "Tableau",
            "Machine Learning", "Statistics",
        ],
        projects=[
            ("Revenue Dashboard", "Built a Tableau dashboard tracking monthly revenue across 12 regions."),
            ("Pricing Analysis", "Used Python and Pandas to analyze price elasticity for a mock product line."),
        ],
        experience=[
            ("Analytics Intern", "Sunrise Retail", "Automated Excel reporting with Python scripts."),
        ],
        coursework=["Business Statistics", "Data Visualization", "Predictive Analytics"],
    ),
    # 6. Frontend developer, low overlap (useful negative control).
    Candidate(
        name="Liam O'Connor",
        email="liam.oconnor@university.edu",
        phone="(617) 555-0173",
        location="Boston, MA",
        university="Northeastern University",
        degree="B.S. in Information Science",
        grad_year="2025",
        gpa="3.39",
        summary=(
            "Frontend-focused intern who builds accessible, responsive web apps. "
            "Experienced with React, TypeScript and modern CSS."
        ),
        skills=[
            "JavaScript", "TypeScript", "React", "HTML", "CSS", "Node.js",
            "Git", "Figma", "Tailwind CSS",
        ],
        projects=[
            ("Campus Marketplace", "Built a React + TypeScript web app for student buy/sell listings."),
            ("Portfolio Site", "Designed and shipped a responsive portfolio with Tailwind CSS and Figma."),
        ],
        experience=[
            ("Frontend Intern", "PixelWorks", "Implemented UI components in React and fixed accessibility issues."),
        ],
        coursework=["Web Development", "Human-Computer Interaction", "Databases"],
    ),
    # 7. Very strong ML/platform match.
    Candidate(
        name="Mei Lin",
        email="mei.lin@university.edu",
        phone="(408) 555-0135",
        location="San Jose, CA",
        university="Carnegie Mellon University",
        degree="M.S. in Machine Learning",
        grad_year="2025",
        gpa="3.95",
        summary=(
            "Machine learning intern with deep experience in Python, SQL and "
            "production ML. Published work in applied NLP and a track record of "
            "deploying models with Docker and Kubernetes."
        ),
        skills=[
            "Python", "SQL", "scikit-learn", "TensorFlow", "Deep Learning", "NLP",
            "Docker", "Kubernetes", "AWS", "Git", "Linux", "CI/CD", "Machine Learning",
        ],
        projects=[
            ("Topic Modeling Pipeline", "Built an NLP pipeline in Python processing 100k documents with spaCy and scikit-learn."),
            ("Model Registry", "Deployed versioned ML models on Kubernetes with automated CI/CD rollbacks."),
        ],
        experience=[
            ("ML Engineering Intern", "CloudScale", "Optimized inference latency 40% and containerized training jobs."),
        ],
        coursework=["Machine Learning", "NLP", "Deep Learning", "Distributed Computing"],
    ),
    # 8. Business/administrative, low overlap (second negative control).
    Candidate(
        name="Noah Williams",
        email="noah.williams@university.edu",
        phone="(215) 555-0108",
        location="Philadelphia, PA",
        university="Temple University",
        degree="B.A. in Economics",
        grad_year="2026",
        gpa="3.22",
        summary=(
            "Economics intern with strong communication and spreadsheet skills. "
            "Looking for an entry-level analytics-adjacent role."
        ),
        skills=[
            "Excel", "Microsoft Office", "SQL", "Tableau", "Statistics",
        ],
        projects=[
            ("Budget Tracker", "Built an Excel budgeting tool with pivot tables for a student organization."),
            ("Market Research", "Compiled and visualized market data in Tableau for a class project."),
        ],
        experience=[
            ("Operations Intern", "City Logistics", "Maintained reports in Excel and supported scheduling."),
        ],
        coursework=["Microeconomics", "Econometrics", "Statistics"],
    ),
]


SAMPLE_JOB_DESCRIPTION = """Data Science Intern

Location: Remote
Duration: 6 months
Team: Data Platform

About the role:
We are looking for a Data Science Intern to help us turn large datasets into
products and decisions. You will work alongside data scientists and engineers
to analyze data, prototype models and communicate results.

Responsibilities:
- Analyze large datasets using Python, SQL and Pandas.
- Build, evaluate and iterate on machine learning models with scikit-learn.
- Perform statistical analysis, hypothesis testing and A/B testing.
- Create clear dashboards and visualizations for stakeholders.
- Collaborate with engineering teams using Git and CI/CD practices.

Required qualifications:
- Strong programming skills in Python and SQL.
- Experience with Pandas, NumPy and scikit-learn.
- Solid foundation in Statistics and Machine Learning.
- Familiarity with Git and Linux.

Preferred (nice to have):
- TensorFlow or PyTorch and Deep Learning experience.
- Cloud platforms such as AWS.
- Containerization with Docker and Kubernetes.
- Natural Language Processing or Computer Vision exposure.
"""


# ---------------------------------------------------------------------------
# PDF rendering
# ---------------------------------------------------------------------------
def _build_styles() -> dict[str, ParagraphStyle]:
    base = getSampleStyleSheet()
    return {
        "name": ParagraphStyle(
            "name", parent=base["Normal"], fontName="Helvetica-Bold",
            fontSize=20, leading=24, textColor=colors.HexColor("#1e293b"),
        ),
        "contact": ParagraphStyle(
            "contact", parent=base["Normal"], fontSize=9, leading=12,
            textColor=colors.HexColor("#475569"),
        ),
        "section": ParagraphStyle(
            "section", parent=base["Normal"], fontName="Helvetica-Bold",
            fontSize=11, leading=14, spaceBefore=10, spaceAfter=4,
            textColor=colors.HexColor("#4f46e5"),
        ),
        "body": ParagraphStyle(
            "body", parent=base["Normal"], fontSize=10, leading=14,
            textColor=colors.HexColor("#1e293b"),
        ),
        "bullet": ParagraphStyle(
            "bullet", parent=base["Normal"], fontSize=10, leading=14,
            leftIndent=14, firstLineIndent=-10,
            textColor=colors.HexColor("#1e293b"),
        ),
    }


def _render_resume(candidate: Candidate, path: Path) -> None:
    styles = _build_styles()
    story: list = []

    story.append(Paragraph(candidate.name, styles["name"]))
    story.append(
        Paragraph(
            f"{candidate.email}  |  {candidate.phone}  |  {candidate.location}",
            styles["contact"],
        )
    )
    story.append(Spacer(1, 4))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#cbd5e1")))
    story.append(Spacer(1, 6))

    story.append(Paragraph("SUMMARY", styles["section"]))
    story.append(Paragraph(candidate.summary, styles["body"]))

    story.append(Paragraph("EDUCATION", styles["section"]))
    story.append(
        Paragraph(
            f"{candidate.university}<br/>{candidate.degree}<br/>"
            f"Expected graduation: {candidate.grad_year} &nbsp; GPA: {candidate.gpa}",
            styles["body"],
        )
    )

    story.append(Paragraph("SKILLS", styles["section"]))
    story.append(Paragraph(", ".join(candidate.skills), styles["body"]))

    if candidate.projects:
        story.append(Paragraph("PROJECTS", styles["section"]))
        for title, desc in candidate.projects:
            story.append(Paragraph(f"&bull; <b>{title}</b> - {desc}", styles["bullet"]))

    if candidate.experience:
        story.append(Paragraph("EXPERIENCE", styles["section"]))
        for role, org, desc in candidate.experience:
            story.append(
                Paragraph(f"&bull; <b>{role}</b>, {org} - {desc}", styles["bullet"])
            )

    if candidate.coursework:
        story.append(Paragraph("COURSEWORK", styles["section"]))
        story.append(Paragraph(", ".join(candidate.coursework), styles["body"]))

    doc = SimpleDocTemplate(
        str(path),
        pagesize=LETTER,
        topMargin=0.8 * inch,
        bottomMargin=0.8 * inch,
        leftMargin=0.9 * inch,
        rightMargin=0.9 * inch,
        title=candidate.name,
    )
    doc.build(story)


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------
def main() -> None:
    RESUMES_DIR.mkdir(parents=True, exist_ok=True)

    for candidate in CANDIDATES:
        path = RESUMES_DIR / f"{candidate.name.replace(' ', '_')}.pdf"
        _render_resume(candidate, path)
        print(f"  created {path.relative_to(BASE_DIR)}")

    JOB_PATH.write_text(SAMPLE_JOB_DESCRIPTION, encoding="utf-8")
    print(f"  created {JOB_PATH.relative_to(BASE_DIR)}")
    print(f"\nDone: {len(CANDIDATES)} resumes + sample job description.")


if __name__ == "__main__":
    main()
