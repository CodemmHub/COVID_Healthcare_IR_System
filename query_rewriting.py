
"""
Medical Query Rewriting
Expands healthcare search queries using a curated synonym dictionary.
"""

import re


MEDICAL_SYNONYMS = {
    "covid": ["COVID-19", "coronavirus disease"],
    "aspirin": ["acetylsalicylic acid"],
    "steroids": ["corticosteroids"],
    "steroid": ["corticosteroid"],
    "blood clots": ["thrombosis", "thromboembolism"],
    "breathing difficulty": ["respiratory distress", "dyspnea"],
    "heart attack": ["myocardial infarction"],
    "high blood pressure": ["hypertension"],
    "low blood pressure": ["hypotension"],
    "kidney failure": ["renal failure"],
    "blood thinning": ["anticoagulation"],
    "lung inflammation": ["pneumonia"],
    # Added for the Week 4 fairness issue: many relevant articles describe
    # elderly patients as "older adults" or "aged", so a query that only says
    # "elderly" misses them (Q5 elderly exposure ratio 0.68 without this).
    "elderly": ["older adults", "aged"],
}


def rewrite_query(query):
    """
    Expand a healthcare query using medical synonyms.

    Returns:
        original_query: The unchanged user query.
        expanded_query: The query with additional terminology.
    """

    original_query = query.strip()

    if not original_query:
        return original_query, original_query

    expanded_terms = []

    # Find medical terms in the original query
    for term, synonyms in MEDICAL_SYNONYMS.items():

        pattern = r"\b" + re.escape(term) + r"\b"

        if re.search(pattern, original_query, flags=re.IGNORECASE):
            expanded_terms.extend(synonyms)

    # Avoid adding duplicate terms
    expanded_terms = list(dict.fromkeys(expanded_terms))

    # Preserve the original query and append expansions
    expanded_query = original_query

    if expanded_terms:
        expanded_query += " " + " ".join(expanded_terms)

    return original_query, expanded_query
