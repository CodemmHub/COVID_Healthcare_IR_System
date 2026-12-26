import streamlit as st

from app_shared import page_header
import pandas as pd

from pathlib import Path
from retrieval_ndcg import InformationRetrieval
from ndcg import calculate_ndcg


# Page settings now come from app.py (one shared app).


# Initialise the information retrieval system
ir_system = InformationRetrieval()


# Load relevance judgements
csv_path = (
    Path(__file__).parent /
    "qrels_test_set_relevence_judged_by_opus_claude.csv"
)

relevance_data = pd.read_csv(csv_path)


# Create a lookup for relevance scores
relevance_lookup = relevance_data.set_index(
    ["query_id", "file_name"]
)["relevance"].to_dict()


# Assignment queries
queries = {
    "Q1": "Does dexamethasone reduce mortality and mechanical ventilation duration in patients with acute respiratory distress syndrome (ARDS)?",
    "Q2": "What are the benefits and risks of corticosteroid treatment in patients with severe COVID-19 pneumonia?",
    "Q3": "Can oral prednisone prevent hospitalization in patients with mild COVID-19 pneumonia treated as outpatients?",
    "Q4": "Is remdesivir effective in reducing the time to clinical improvement in hospitalized adults with severe COVID-19?",
    "Q5": "Are corticosteroids effective and safe for treating elderly patients with COVID-19?"
}


# Page title
page_header("w4_ndcg", "nDCG@5 Evaluation")


# Query selection
selected_query = st.selectbox(
    "Select an assignment query:",
    list(queries.items()),
    format_func=lambda query: f"{query[0]} - {query[1]}"
)

selected_query_id = selected_query[0]
selected_query_text = selected_query[1]


# Calculate nDCG@5
if st.button("Calculate nDCG@5"):

    # Retrieve the top 5 documents
    results = ir_system.search(selected_query_text, top_k=5)

    # Collect relevance scores for retrieved documents
    relevance_scores = []

    for result in results:

        document_id = result["id"]

        relevance = relevance_lookup.get(
            (selected_query_id, document_id), 0
        )

        relevance_scores.append(relevance)

    # Get relevance scores for all 24 judged documents
    ideal_relevance_scores = relevance_data[
        relevance_data["query_id"] == selected_query_id
    ]["relevance"].tolist()

    # Calculate nDCG@5
    ndcg = calculate_ndcg(
        relevance_scores,
        5,
        ideal_relevance_scores
    )

    # Display evaluation result
    st.subheader("Evaluation Result")

    st.metric(
        label="nDCG@5",
        value=f"{ndcg:.4f}"
    )

    st.write(f"nDCG percentage: **{ndcg * 100:.2f}%**")

    # Display retrieved documents
    st.subheader("Retrieved Documents")

    for rank, result in enumerate(results, start=1):

        relevance = relevance_lookup.get(
            (selected_query_id, result["id"]), 0
        )

        st.write(f"**Rank {rank}: {result['title']}**")
        st.write(f"Similarity: {result['score']:.4f}")
        st.write(f"Relevance: {relevance}")
        st.divider()
