"""
Week 6 page: does the learned ranker beat the hand-set weights?

Runs Michael's evaluate_pairwise.py live (same numbers as Chapter 4, Table 4.1)
and shows the weight the model learned for each feature, which explains why
the learned ranking often matches plain TF-IDF.
"""

import altair as alt
import pandas as pd
import streamlit as st

from app_shared import get_pairwise_bundle, get_qrels_54, get_web_system, page_header
from evaluate_pairwise import evaluate_rankings


page_header("w6_ltr_eval", "Learned ranking: results")

system = get_web_system()
model, vectorizer = get_pairwise_bundle()


@st.cache_data
def run():
    return evaluate_rankings(system, get_qrels_54(), model, vectorizer)


results = run()

st.markdown("**Averages over the five judged questions**")
means = results.groupby("Ranking", sort=False)[["P@5", "nDCG@5"]].mean()
st.dataframe(means.round(3), width="stretch")

metric = st.segmented_control("Show per question", ["nDCG@5", "P@5"], default="nDCG@5")
chart = (
    alt.Chart(results)
    .mark_bar()
    .encode(
        x=alt.X("Query:N", title=None),
        xOffset="Ranking:N",
        y=alt.Y(f"{metric}:Q", scale=alt.Scale(domain=[0, 1])),
        color=alt.Color("Ranking:N", legend=alt.Legend(orient="bottom", title=None)),
        tooltip=["Query", "Ranking", alt.Tooltip(f"{metric}:Q", format=".3f")],
    )
    .properties(height=320)
)
st.altair_chart(chart, width="stretch")

st.markdown("**What the model learned**")
features = ["TF-IDF similarity", "Query-term coverage", "Title similarity", "Document length"]
weights = pd.DataFrame({"Feature": features, "Weight": model.coef_.ravel()})
st.altair_chart(
    alt.Chart(weights).mark_bar().encode(
        x=alt.X("Weight:Q"), y=alt.Y("Feature:N", sort="-x", title=None),
        tooltip=["Feature", alt.Tooltip("Weight:Q", format=".3f")],
    ).properties(height=180),
    width="stretch",
)
st.info(
    "All four features describe the text, so where one article clearly matches the query best "
    "the learned ranking ends up the same as plain TF-IDF (Q1, Q3, Q5). Peer review, citations "
    "and recency are not features yet, which is the obvious next step. Note: 39 of the 54 "
    "articles also appear in the TREC-COVID training pool, so these scores may be optimistic."
)
