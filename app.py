"""
COVID-19 Healthcare IR System: shared group app.

This file is only the menu. Each week's group adds its pages to the
sidebar below, so the team has ONE link for the report and the video.

Michael's original apps (precision_gui.py, ndcg_gui.py, comparison_gui.py)
are used here as they are, without changes, and still work on their own.

Run locally:  streamlit run app.py
"""

import streamlit as st


st.set_page_config(page_title="COVID-19 Healthcare IR System", layout="wide")


pages = {
    "Week 4: Evaluating Performance and Fairness": [
        # Michael's apps (unchanged)
        st.Page("precision_gui.py", title="Precision@5"),
        st.Page("ndcg_gui.py", title="nDCG@5"),
        st.Page("comparison_gui.py", title="Precision vs nDCG"),
        # Week 4 additions
        st.Page("app_pages/w4_ranker_comparison.py", title="Ranker comparison: TF-IDF vs BM25"),
        st.Page("app_pages/w4_interleaving.py", title="Online experiment: interleaving"),
        st.Page("app_pages/w4_fairness.py", title="Fairness: exposure by patient group"),
    ],
    "Week 5: Retrieval Infrastructure Design": [
        # Michael's crawled-web search engine (crawling, indexing, personalisation)
        st.Page("web_gui.py", title="Web search and related articles"),
        # Week 4 measures applied to each user role
        st.Page("app_pages/w5_role_evaluation.py", title="Personalisation check by role"),
    ],
    # Week 6 group: add your section here, for example
    # "Week 6: Learning to Rank and Efficiency": [st.Page("app_pages/w6_....py", title="...")],
}

st.navigation(pages).run()
