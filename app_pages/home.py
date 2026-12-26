"""
Home page: the project title, a short intro, and one card per week.

Each week card opens that week's home page, which introduces every page in
that week, so anyone (including the marker) can find any part of the system. The sidebar menu
still lists every page. Layout helpers live in app_style.py.
"""

from pathlib import Path

import streamlit as st

from app_content import COURSE, TITLE, WEEKS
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
    tag="TREC-COVID corpus",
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
for column, (number, week) in zip(weeks, WEEKS.items()):
    with column:
        week_card(f"Week {number}", week["title"], week["summary"], week["url"], week["accent"])

st.caption("For learning only. The articles come from the TREC-COVID collection; nothing here is medical advice.")
