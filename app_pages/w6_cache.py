"""
Week 6 page: how much the result cache saves.

The first search does all the work (TF-IDF scoring plus role weights for every
article). The cache keeps the result, keyed by query, number of results and
role, so repeating the same search just looks it up.
"""

import altair as alt
import pandas as pd
import streamlit as st

from app_shared import page_header, time_search
from week4_config import QUERIES


page_header("w6_cache", "Cache speed check")

query_id = st.selectbox("Question", list(QUERIES), format_func=lambda q: f"{q}: {QUERIES[q]}")
role = st.segmented_control("Role", ["patient", "clinician", "researcher"], default="patient")
repeats = st.slider("How many times to run the same search", 5, 30, 10)

if st.button("Run the test", type="primary"):
    timings = time_search(QUERIES[query_id], profile=role or "patient", repeats=repeats)
    data = pd.DataFrame({
        "Run": range(1, repeats + 1),
        "Milliseconds": [t * 1000 for t in timings],
        "Cache": ["Empty (first search)"] + ["Hit"] * (repeats - 1),
    })
    first, cached = timings[0] * 1000, sum(timings[1:]) / (repeats - 1) * 1000
    a, b = st.columns(2)
    a.metric("First search", f"{first:.2f} ms")
    b.metric("Average cached search", f"{cached:.4f} ms",
             delta=f"{(1 - cached / first) * 100:.1f}% faster" if first else None)
    st.altair_chart(
        alt.Chart(data).mark_bar().encode(
            x=alt.X("Run:O"), y=alt.Y("Milliseconds:Q"),
            color=alt.Color("Cache:N", legend=alt.Legend(orient="bottom", title=None)),
            tooltip=["Run", alt.Tooltip("Milliseconds:Q", format=".4f"), "Cache"],
        ).properties(height=280),
        width="stretch",
    )
    st.caption("Timings are from the server running this app, so they vary a little each time.")

st.info(
    "The cache holds up to 100 searches and drops the oldest when full. The key includes the role, "
    "so a Patient result is never shown to a Clinician. With 54 articles one search is already fast; "
    "the saving matters when the collection and the number of users grow."
)
