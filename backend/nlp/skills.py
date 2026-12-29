"""Technical-skill extraction.

Why not plain spaCy NER?
------------------------
The small English model (``en_core_web_sm``) has NO "skill" entity label. Its
NER can tell you ORG / PERSON / GPE, but it will not label "Python", "React"
or "SQL" as a skill. A pure-NER approach therefore silently misses exactly
the things a recruiter cares about.

Instead we use the standard, reliable approach: a curated lexicon of
canonical skills and their common aliases, matched with spaCy's
``PhraseMatcher``. This is fast, fully offline, and easy to extend.

Design notes:
    * Matching is case-insensitive (``attr="LOWER"``).
    * Only the tokenizer runs during extraction (``nlp.make_doc``), so we skip
      the tagger/parser/NER and stay fast.
    * Ambiguous bare words that collide with ordinary English ("go", "rest",
      "express", "spring", "notion", "excel" as a verb, ...) are intentionally
      NOT matched as bare tokens; they are matched via unambiguous multi-word
      aliases instead. This keeps false positives low.
"""

from __future__ import annotations

import spacy
from spacy.matcher import PhraseMatcher

# ---------------------------------------------------------------------------
# Curated skill lexicon: canonical name -> list of surface variants.
# Variants are matched case-insensitively. Extend freely.
# ---------------------------------------------------------------------------
SKILL_LEXICON: dict[str, list[str]] = {
    # --- Programming languages ---
    "Python": ["python"],
    "Java": ["java"],
    "JavaScript": ["javascript", "js", "es6"],
    "TypeScript": ["typescript", "ts"],
    "C++": ["c++", "cpp"],
    "C#": ["c#", "csharp", "c sharp"],
    "C": ["c programming", "c language"],
    "Go": ["golang"],
    "R": ["r language", "r programming", "r studio"],
    "SQL": ["sql", "sql query", "sql queries", "t-sql", "pl/sql"],
    "MATLAB": ["matlab"],
    "Scala": ["scala"],
    "Kotlin": ["kotlin"],
    "Swift": ["swift programming", "swift language", "swiftui", "swift ui"],
    "PHP": ["php"],
    "Ruby": ["ruby"],
    "Bash": ["bash", "shell scripting", "shell script", "bash scripting"],
    "HTML": ["html", "html5"],
    "CSS": ["css", "css3"],
    "SAS": ["sas"],
    "Dart": ["dart"],

    # --- Data science / machine learning ---
    "Machine Learning": ["machine learning", "ml", "ml model", "ml models",
                         "predictive model", "predictive modeling"],
    "Deep Learning": ["deep learning", "neural network", "neural networks"],
    "Artificial Intelligence": ["artificial intelligence", "ai"],
    "Natural Language Processing": ["natural language processing", "nlp",
                                   "text mining", "computational linguistics"],
    "Computer Vision": ["computer vision", "image recognition", "image processing"],
    "Data Science": ["data science", "data scientist"],
    "Data Analysis": ["data analysis", "data analytics", "analytical skills"],
    "Data Mining": ["data mining"],
    "Statistics": ["statistics", "statistical analysis", "statistical modeling",
                   "applied statistics", "hypothesis testing"],
    "A/B Testing": ["a/b testing", "split testing", "ab testing"],
    "Time Series": ["time series", "time series analysis", "forecasting"],
    "Feature Engineering": ["feature engineering", "feature selection"],
    "Reinforcement Learning": ["reinforcement learning"],
    "Generative AI": ["generative ai", "genai", "generative adversarial network", "gan"],
    "Large Language Models": ["large language model", "large language models",
                              "llm", "llms", "prompt engineering"],
    "Recommender Systems": ["recommender system", "recommender systems",
                            "recommendation system", "recommendation systems"],
    "TensorFlow": ["tensorflow"],
    "PyTorch": ["pytorch"],
    "Keras": ["keras"],
    "scikit-learn": ["scikit-learn", "sklearn", "sci-kit learn"],
    "XGBoost": ["xgboost"],
    "LightGBM": ["lightgbm"],
    "Pandas": ["pandas"],
    "NumPy": ["numpy"],
    "SciPy": ["scipy"],
    "Matplotlib": ["matplotlib"],
    "Seaborn": ["seaborn"],
    "Plotly": ["plotly"],
    "OpenCV": ["opencv"],
    "Hugging Face": ["hugging face", "huggingface", "transformers library"],
    "spaCy": ["spacy"],
    "NLTK": ["nltk"],
    "MLflow": ["mlflow"],
    "Jupyter": ["jupyter", "jupyter notebook", "jupyter notebooks",
                "google colab", "colab"],

    # --- Data engineering / databases ---
    "ETL": ["etl", "etl pipeline", "data pipeline", "data pipelines"],
    "Apache Spark": ["apache spark", "pyspark", "spark sql"],
    "Apache Airflow": ["apache airflow", "airflow", "dagster"],
    "Kafka": ["kafka", "apache kafka"],
    "Hadoop": ["hadoop", "apache hadoop"],
    "dbt": ["dbt", "data build tool"],
    "Data Warehousing": ["data warehouse", "data warehousing", "data modeling"],
    "BigQuery": ["bigquery", "google bigquery"],
    "Snowflake": ["snowflake"],
    "Redshift": ["redshift", "amazon redshift"],
    "Databricks": ["databricks"],
    "PostgreSQL": ["postgresql", "postgres"],
    "MySQL": ["mysql"],
    "SQL Server": ["sql server", "microsoft sql server", "mssql"],
    "MongoDB": ["mongodb", "mongo"],
    "Cassandra": ["apache cassandra"],
    "Redis": ["redis"],
    "Elasticsearch": ["elasticsearch", "elastic search"],
    "DynamoDB": ["dynamodb", "dynamo db"],
    "SQLite": ["sqlite"],
    "Oracle Database": ["oracle database", "oracle sql", "oracle"],

    # --- Cloud / DevOps ---
    "AWS": ["aws", "amazon web services"],
    "Azure": ["azure", "microsoft azure"],
    "Google Cloud": ["google cloud", "gcp", "google cloud platform"],
    "Docker": ["docker", "docker containers", "containerization"],
    "Kubernetes": ["kubernetes", "k8s"],
    "Terraform": ["terraform", "infrastructure as code", "iac"],
    "CI/CD": ["ci/cd", "continuous integration", "continuous deployment",
              "continuous delivery"],
    "GitHub Actions": ["github actions"],
    "Jenkins": ["jenkins"],
    "Linux": ["linux", "unix", "ubuntu", "debian", "centos"],
    "Git": ["git", "github", "gitlab", "version control"],
    "REST API": ["rest api", "restful api", "restful"],
    "GraphQL": ["graphql"],
    "Microservices": ["microservices", "microservices architecture"],
    "Serverless": ["serverless", "aws lambda", "lambda"],

    # --- Web: frontend ---
    "React": ["react", "react.js", "reactjs"],
    "Vue": ["vue", "vue.js", "vuejs"],
    "Angular": ["angular", "angularjs"],
    "Svelte": ["svelte"],
    "Next.js": ["next.js", "nextjs"],
    "React Native": ["react native"],
    "Tailwind CSS": ["tailwind", "tailwind css", "tailwindcss"],
    "Bootstrap": ["bootstrap"],
    "Redux": ["redux", "redux toolkit"],
    "Vite": ["vite"],

    # --- Web: backend ---
    "Node.js": ["node.js", "nodejs", "node"],
    "Express": ["express.js", "expressjs", "node express"],
    "Django": ["django"],
    "Flask": ["flask"],
    "FastAPI": ["fastapi"],
    "Spring Boot": ["spring boot", "spring framework", "springboot"],
    ".NET": [".net", "dotnet", "asp.net", "asp net"],
    "Laravel": ["laravel"],
    "Ruby on Rails": ["ruby on rails", "rails"],

    # --- Tools / workplace ---
    "Excel": ["excel", "microsoft excel", "ms excel", "excel spreadsheets"],
    "Tableau": ["tableau"],
    "Power BI": ["power bi", "powerbi"],
    "VS Code": ["vs code", "visual studio code"],
    "Postman": ["postman"],
    "Figma": ["figma"],
    "Agile": ["agile", "agile methodology", "scrum", "kanban"],
    "Jira": ["jira"],
    "LaTeX": ["latex"],
    "Microsoft Office": ["microsoft office", "ms office", "office 365", "powerpoint"],
    "Google Workspace": ["google workspace", "google sheets", "g suite", "gsuite"],
}


class SkillExtractor:
    """Extract canonical technical skills from free text using spaCy.

    Usage::

        nlp = spacy.load("en_core_web_sm")
        extractor = SkillExtractor(nlp)
        extractor.extract("Python, SQL and react.js")
        # -> ['Python', 'React', 'SQL']
    """

    def __init__(self, nlp: spacy.language.Language) -> None:
        self._nlp = nlp
        self._matcher = PhraseMatcher(nlp.vocab, attr="LOWER")
        # spaCy's PhraseMatcher keys must be strings, and matches return the
        # string-store hash of the key (not the key itself). Map that hash
        # back to the canonical skill name.
        self._hash_to_canonical: dict[int, str] = {}

        for idx, (canonical, variants) in enumerate(SKILL_LEXICON.items()):
            key = str(idx)
            self._hash_to_canonical[nlp.vocab.strings[key]] = canonical
            patterns = []
            for variant in variants:
                if not variant or not variant.strip():
                    continue
                doc = nlp.make_doc(variant.lower())
                if len(doc) > 0:
                    patterns.append(doc)
            if patterns:
                # The match key is the lexicon index as a string, so a match
                # maps straight back to its canonical skill.
                self._matcher.add(key, patterns)

    def extract(self, text: str) -> list[str]:
        """Return a sorted list of canonical skills found in ``text``."""
        if not text or not text.strip():
            return []

        # make_doc() only tokenizes (no tagger/parser/NER) -> fast.
        doc = self._nlp.make_doc(text)
        found = {
            self._hash_to_canonical[match_id]
            for match_id, _start, _end in self._matcher(doc)
        }
        return sorted(found)
