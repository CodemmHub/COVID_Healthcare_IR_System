"""
Week 6 page: query rewriting, and whether it fixes the elderly fairness gap.

The visitor picks a judged question and the extra words to add. The page then
scores the original and the rewritten query with the same measures as Week 4,
so any change in quality or fairness is visible straight away.
"""

import math

import pandas as pd
import streamlit as st

from app_shared import MODES, documents_by_id, page_header, score_query
from query_rewriting import MEDICAL_SYNONYMS, rewrite_query
from week4_config import QUERIES


page_header("w6_rewriting", "Query rewriting check")

st.markdown(
    "Query rewriting adds words a relevant article might use instead of the user's words. "
    "In Week 4 we found that many relevant articles say **older adults** where the question says "
    "**elderly**, so those articles were ranked too low (exposure ratio below 0.8)."
)

query_id = st.selectbox("Question", list(QUERIES), index=4,
                        format_func=lambda q: f"{q}: {QUERIES[q]}")
query = QUERIES[query_id]
mode = st.selectbox("Ranking", list(MODES), index=0)

# Suggest the dictionary expansion, but let the visitor change it freely
suggested = rewrite_query(query)[1][len(query):].strip()
extra = st.text_input("Words to add", value=suggested,
                      help="Pre-filled from the medical synonym dictionary. Edit or clear it to experiment.")
rewritten = f"{query} {extra}".strip()

before = score_query(query_id, query, mode)
after = score_query(query_id, rewritten, mode)


def show(value):
    return "n/a" if value is None or (isinstance(value, float) and math.isnan(value)) else f"{value:.3f}"


def change(new, old):
    if any(isinstance(v, float) and math.isnan(v) for v in (new, old)):
        return None
    return f"{new - old:+.3f}"


columns = st.columns(3)
for column, name in zip(columns, ["P@5", "nDCG@5", "Elderly exposure"]):
    column.metric(name, show(after[name]), delta=change(after[name], before[name]))
st.caption("Numbers are for the rewritten query; the small figure is the change from the original. "
           "Elderly exposure only applies to questions with judged elderly articles (mainly Q5); "
           "1.0 is fair and below 0.8 is under-exposed.")

docs = documents_by_id()
left, right = st.columns(2)
for column, label, result in [(left, "Original query", before), (right, "Rewritten query", after)]:
    with column:
        st.markdown(f"**{label}: top 5**")
        for rank, doc_id in enumerate(result["ids"][:5], start=1):
            st.markdown(f"{rank}. [{docs[doc_id]['title']}]({docs[doc_id]['url']})")

st.subheader("Dictionary rewriting on all five questions")
st.markdown(
    "Not every synonym helps. Adding *COVID-19 coronavirus disease* to questions that already say "
    "COVID-19 shifts the weight away from the treatment words, while *older adults* fixes Q5. "
    "That is why rewriting stays off in normal search and is only used where it is tested."
)


@st.cache_data
def all_questions(mode):
    rows = []
    for qid, text in QUERIES.items():
        for label, q in [("Original", text), ("Rewritten", rewrite_query(text)[1])]:
            scores = score_query(qid, q, mode)
            rows.append({"Question": qid, "Version": label,
                         "P@5": scores["P@5"], "nDCG@5": scores["nDCG@5"]})
    return pd.DataFrame(rows)


table = all_questions(mode).pivot(index="Question", columns="Version", values="nDCG@5")
st.dataframe(table.round(3), width="stretch")
st.bar_chart(table, stack=False)

with st.expander("The synonym dictionary"):
    st.dataframe(pd.DataFrame({"Term": list(MEDICAL_SYNONYMS),
                               "Added words": [", ".join(v) for v in MEDICAL_SYNONYMS.values()]}),
                 hide_index=True, width="stretch")
