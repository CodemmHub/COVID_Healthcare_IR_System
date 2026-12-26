"""
COVID-19 Healthcare IR System: the one shared group app.

This file is only the menu. Every page lives in its own file, grouped by the
week (and report chapter) it belongs to, so the report and the video can
point to one link. Page text (who built it, why it is here) is in
app_content.py; shared loading code is in app_shared.py.

Run locally:  streamlit run app.py
"""

import streamlit as st


st.set_page_config(
    page_title="COVID-19 Health Article Search",
    page_icon=":material/medical_services:",
    layout="wide",
    initial_sidebar_state="auto",   # collapses into a menu button on phones
)

# Fonts, colours and card styles for every page (see app_style.py)
from app_style import inject
inject()


pages = {
    "Start here": [
        st.Page("app_pages/home.py", title="Home", icon=":material/home:", default=True),
        st.Page("app_pages/about.py", title="About and team", icon=":material/groups:"),
    ],
    "Week 4: Evaluation and fairness": [
        st.Page("app_pages/week_4.py", title="Week 4 home", icon=":material/space_dashboard:"),
        st.Page("precision_gui.py", title="Precision@5"),
        st.Page("ndcg_gui.py", title="nDCG@5"),
        st.Page("comparison_gui.py", title="Precision vs nDCG"),
        st.Page("app_pages/w4_ranker_comparison.py", title="Ranker comparison: TF-IDF vs BM25"),
        st.Page("app_pages/w4_interleaving.py", title="Online experiment: interleaving"),
        st.Page("app_pages/w4_fairness.py", title="Fairness: exposure by patient group"),
    ],
    "Week 5: Crawl and personalise": [
        st.Page("app_pages/week_5.py", title="Week 5 home", icon=":material/space_dashboard:"),
        st.Page("web_gui.py", title="Web search and related articles"),
        st.Page("app_pages/w5_role_evaluation.py", title="Personalisation check by role"),
    ],
    "Week 6: Learn to rank, speed": [
        st.Page("app_pages/week_6.py", title="Week 6 home", icon=":material/space_dashboard:"),
        st.Page("pairwise_gui.py", title="Learned ranking vs TF-IDF"),
        st.Page("app_pages/w6_ltr_evaluation.py", title="Learned ranking: results"),
        st.Page("app_pages/w6_query_rewriting.py", title="Query rewriting check"),
        st.Page("app_pages/w6_cache.py", title="Cache speed check"),
    ],
}

st.navigation(pages).run()
