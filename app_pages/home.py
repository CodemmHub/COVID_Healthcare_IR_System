"""
Home page: the project title, a short intro, and one card per week.

Each week card lists that week's pages and opens them, so anyone (including
the marker) can find every part of the system from here. The sidebar menu
still lists every page. Layout helpers live in app_style.py.
"""

from pathlib import Path

import streamlit as st

from app_content import COURSE, TITLE
from app_style import hero, week_card


# The final report goes here once the team has finished it (commit it to GitHub
# with this exact name and the download button switches on by itself).
PAPER = Path(__file__).parent.parent / "docs" / "CS3308_Final_Report.pdf"

hero(
    COURSE,
    TITLE,
    "Our group project: a search engine for COVID-19 research articles. It crawls 54 "
    "articles from our own test website, ranks them for patients, clinicians and "
    "researchers, learns to rank from expert judgements, and checks its own quality, "
    "fairness and speed. Start with any week below.",
)

left, right, _ = st.columns([1.2, 1.4, 1.4], vertical_alignment="center")
with left:
    if PAPER.exists():
        st.download_button("Download the full paper", PAPER.read_bytes(), file_name=PAPER.name,
                           mime="application/pdf", type="primary", icon=":material/download:",
                           width="stretch")
    else:
        st.button("Full paper (coming soon)", disabled=True, icon=":material/description:",
                  width="stretch")
with right:
    st.page_link("app_pages/about.py", label="About the project and team", icon=":material/groups:")

weeks = st.columns(3)
with weeks[0]:
    week_card(
        "Week 4", "Evaluation and fairness",
        "How we measure a good ranking, compare two rankers with an online experiment, "
        "and check whether elderly patients get fair exposure.",
        [("Ranker comparison: TF-IDF vs BM25", "w4_ranker_comparison"),
         ("Precision@5", "precision_gui"), ("nDCG@5", "ndcg_gui"),
         ("Precision vs nDCG", "comparison_gui"),
         ("Online experiment: interleaving", "w4_interleaving"),
         ("Fairness: exposure by patient group", "w4_fairness")],
        "#1B6F74",
    )
with weeks[1]:
    week_card(
        "Week 5", "Crawl and personalise",
        "The crawler collects 54 linked article pages, indexes them, removes duplicates, "
        "and ranks them for patients, clinicians or researchers.",
        [("Web search and related articles", "web_gui"),
         ("Personalisation check by role", "w5_role_evaluation")],
        "#2D5C7A",
    )
with weeks[2]:
    week_card(
        "Week 6", "Learn to rank and speed",
        "A model learns ranking from expert judgements, a cache makes repeat searches "
        "instant, and medical synonyms close the elderly fairness gap.",
        [("Learned ranking vs TF-IDF", "pairwise_gui"),
         ("Learned ranking: results", "w6_ltr_evaluation"),
         ("Query rewriting check", "w6_query_rewriting"),
         ("Cache speed check", "w6_cache")],
        "#3F7F8C",
    )

st.caption("For learning only. The articles come from the TREC-COVID collection; nothing here is medical advice.")
