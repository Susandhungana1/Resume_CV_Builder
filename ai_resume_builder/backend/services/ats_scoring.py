import re
from typing import Dict, List
from sklearn.feature_extraction.text import TfidfVectorizer

CORE_SECTIONS = {
    "summary": 10,
    "experience": 30,
    "skills": 25,
    "projects": 20,
    "education": 15
}

SKILL_SYNONYMS = {
    "python": ["python3", "py"],
    "machine learning": ["ml", "machine-learning"],
    "deep learning": ["dl"],
    "react": ["reactjs", "react.js"],
    "node": ["nodejs", "node.js"]
}

STOPWORDS = {
    "and", "the", "to", "of", "a", "in", "for", "with",
    "on", "as", "is", "are", "experience", "work", "job"
}

def normalize_text(text: str) -> str:
    text = text.lower()
    text = re.sub(r'[^a-z0-9\s]', ' ', text)
    return re.sub(r'\s+', ' ', text).strip()

def normalize_skills(words: set) -> set:
    normalized = set(words)
    for main, variants in SKILL_SYNONYMS.items():
        if any(v in words for v in variants):
            normalized.add(main)
    return normalized


def extract_sections(resume_text: str) -> Dict[str, bool]:
    found = {}
    text = resume_text.lower()
    for section in CORE_SECTIONS:
        found[section] = section in text
    return found

def extract_keywords_tfidf(jd_text: str, top_k: int = 25) -> List[str]:
    vectorizer = TfidfVectorizer(
        stop_words="english",
        ngram_range=(1, 2),
        max_features=500
    )
    tfidf = vectorizer.fit_transform([jd_text])
    scores = zip(vectorizer.get_feature_names_out(), tfidf.toarray()[0])
    sorted_keywords = sorted(scores, key=lambda x: x[1], reverse=True)
    return [kw for kw, _ in sorted_keywords[:top_k]]


def calculate_ats_score(resume_text: str, job_description: str) -> Dict:
    resume_clean = normalize_text(resume_text)
    jd_clean = normalize_text(job_description)

    resume_words = set(resume_clean.split())
    resume_words = normalize_skills(resume_words)

    # Keyword Extraction
    target_keywords = set(extract_keywords_tfidf(jd_clean))

    matched = target_keywords & resume_words
    missing = target_keywords - resume_words

    keyword_score = (len(matched) / len(target_keywords)) * 60 if target_keywords else 0

    # Section Scoring
    sections_found = extract_sections(resume_text)
    section_score = sum(
        CORE_SECTIONS[s] for s, found in sections_found.items() if found
    )

    # Final Score
    final_score = round(min(100, keyword_score + section_score))

    # Feedback
    feedback = []

    if missing:
        feedback.append(
            f"Add missing keywords such as: {', '.join(list(missing)[:5])}"
        )

    missing_sections = [s for s, found in sections_found.items() if not found]
    if missing_sections:
        feedback.append(
            f"Consider adding sections: {', '.join(missing_sections)}"
        )

    return {
        "ats_score": final_score,
        "keyword_match_percent": round((len(matched) / len(target_keywords)) * 100, 2),
        "matched_keywords": list(matched),
        "missing_keywords": list(missing),
        "section_coverage": sections_found,
        "feedback": feedback or ["Resume is well optimized for ATS."]
    }
