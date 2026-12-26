"""
Things every app page needs, loaded once and shared.

@st.cache_resource builds each search system one time when the app starts,
instead of on every click, which keeps the pages fast. Every page also uses
page_header() so the app explains itself the same way everywhere.
"""

import time

import joblib
import streamlit as st

from app_content import PAGES
from retrieval import InformationRetrieval
from retrieval_bm25 import BM25Retrieval
from week4_config import TOP_K, load_qrels


# ---------------------------------------------------------------------------
# Page header
# ---------------------------------------------------------------------------
def page_header(page_key, title):
    """Title plus a short 'what is this / why is it here' box for one page."""
    from app_style import page_head
    info = PAGES[page_key]
    page_head(f"{info['week']}, {info['chapter']} of the report", title)
    with st.expander("About this page", expanded=False):
        st.markdown(f"**What it shows:** {info['what']}  \n**Why it is here:** {info['why']}")


def header(title):
    """Week 4 pages: same header plus the reminder of what Ranker A and B are."""
    keys = {
        "Ranker comparison: TF-IDF vs BM25": "w4_rankers",
        "Online experiment: team-draft interleaving": "w4_interleaving",
        "Fairness: exposure by patient group": "w4_fairness",
    }
    page_header(keys[title], title)
    st.caption("Ranker A = TF-IDF + cosine similarity. Ranker B = BM25. "
               "Both use the same 24 documents and preprocessing.")


# ---------------------------------------------------------------------------
# Week 4: the 24-document rankers
# ---------------------------------------------------------------------------
@st.cache_resource(show_spinner="Loading the Week 4 search indexes...")
def get_rankers():
    """Ranker A (Michael's TF-IDF) and Ranker B (BM25)."""
    return {"TF-IDF": InformationRetrieval(), "BM25": BM25Retrieval()}


@st.cache_data
def get_qrels():
    """Liz's relevance judgements for the first 24 documents."""
    return load_qrels()


# ---------------------------------------------------------------------------
# Weeks 5 and 6: the 54-article web system and the learned model
# ---------------------------------------------------------------------------
@st.cache_resource(show_spinner="Loading the 54 articles and their search index...")
def get_web_system():
    """Week 5: Michael's crawled 54-article web search system, built once."""
    from web_system import WebInformationRetrievalSystem
    return WebInformationRetrievalSystem()


@st.cache_resource(show_spinner="Loading the learned ranking model...")
def get_pairwise_bundle():
    """Week 6: the trained pairwise model and the TF-IDF vectorizer it was trained with."""
    from evaluate_pairwise import MODEL_FILE
    bundle = joblib.load(MODEL_FILE)
    return bundle["model"], bundle["vectorizer"]


@st.cache_data
def get_qrels_54():
    """Judgements for all 54 articles (24 original + 30 added)."""
    from week5_evaluation import load_qrels_54
    return load_qrels_54()


# Ranking options used on the Home page and the query rewriting page
MODES = {
    "Text only (TF-IDF)": None,
    "Patient": "patient",
    "Clinician": "clinician",
    "Researcher": "researcher",
    "Learned (pairwise LTR)": "ltr",
}


def rank_ids(query, mode):
    """All article ids for a query, best first, for one ranking option."""
    system = get_web_system()
    profile = MODES[mode]
    if profile == "ltr":
        from evaluate_pairwise import rank_documents_pairwise
        model, vectorizer = get_pairwise_bundle()
        return rank_documents_pairwise(query, system.documents, model, vectorizer)
    from week5_evaluation import ranked_ids
    return [str(i) for i in ranked_ids(system, query, profile)]


def documents_by_id():
    """Article id -> article dict, for showing titles and links."""
    return {str(d["id"]): d for d in get_web_system().documents}


def score_query(query_id, query, mode):
    """P@5, nDCG@5 and elderly exposure ratio for one judged query and ranking."""
    from week5_evaluation import exposure_ratio, ndcg_at_k
    judged = get_qrels_54()
    judged = judged[judged.query_id == query_id]
    grades = dict(zip(judged.doc_id.astype(str), judged.relevance))
    groups = dict(zip(judged.doc_id.astype(str), judged.bias_group))
    ids = rank_ids(query, mode)
    return {
        "P@5": sum(grades.get(d, 0) > 0 for d in ids[:TOP_K]) / TOP_K,
        "nDCG@5": ndcg_at_k(ids, grades),
        "Elderly exposure": exposure_ratio(ids, grades, groups, "elderly"),
        "ids": ids,
    }


def time_search(query, profile="patient", repeats=10):
    """Seconds per search: first run with an empty cache, then cached repeats."""
    engine = get_web_system().search_engine
    engine.clear_cache()
    timings = []
    for _ in range(repeats):
        start = time.perf_counter()
        engine.search(query, top_k=10, user_profile=profile)
        timings.append(time.perf_counter() - start)
    return timings
