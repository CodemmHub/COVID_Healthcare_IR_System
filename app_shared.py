"""
Things every app page needs, loaded once and shared.

@st.cache_resource builds both search indexes one time when the app starts,
instead of on every click, which keeps the pages fast.
"""

import streamlit as st

from retrieval import InformationRetrieval
from retrieval_bm25 import BM25Retrieval
from week4_config import load_qrels


@st.cache_resource
def get_rankers():
    """Ranker A (Michael's TF-IDF) and Ranker B (BM25)."""
    return {"TF-IDF": InformationRetrieval(), "BM25": BM25Retrieval()}


@st.cache_data
def get_qrels():
    """Liz's relevance judgements."""
    return load_qrels()


def header(title):
    """Same heading on every Week 4 page."""
    st.title("COVID-19 Healthcare Information Retrieval")
    st.subheader(title)
    st.caption("Ranker A = TF-IDF + cosine similarity. Ranker B = BM25. "
               "Both use the same 24 documents and preprocessing.")


@st.cache_resource
def get_web_system():
    """Week 5: Michael's crawled 54-article web search system, built once."""
    from web_system import WebInformationRetrievalSystem
    return WebInformationRetrievalSystem()
