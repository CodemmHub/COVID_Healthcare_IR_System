"""Week 5 page: do the user roles keep results relevant and fair?"""

import streamlit as st

from app_shared import get_web_system
from week5_evaluation import evaluate, summary


st.title("COVID-19 Healthcare Information Retrieval")
st.subheader("Personalisation check: Week 4 measures for each user role")
st.caption("54 crawled articles. 'Text only' is plain TF-IDF with no personalisation. "
           "Patient, Clinician and Researcher add peer review, citations and recency "
           "with different weights.")

system = get_web_system()


@st.cache_data
def run_evaluation():
    return evaluate(system)


results = run_evaluation()

st.markdown("**Averages over the five queries**")
st.dataframe(summary(results).round(3), width="stretch")

st.markdown("**nDCG@5 per query**")
ndcg = results.pivot(index="Query", columns="Ranking", values="nDCG@5")
st.dataframe(ndcg.round(3), width="stretch")
st.bar_chart(ndcg, stack=False)

st.info("The relevance judgements measure topic match only, not quality. "
        "A role can rank slightly lower on nDCG while putting more trustworthy "
        "or more recent evidence first, which is the point of personalising.")
