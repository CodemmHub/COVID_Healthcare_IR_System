
import streamlit as st

from app_shared import page_header
import pandas as pd
from pathlib import Path

from retrieval_precision import InformationRetrieval
from precision import calculate_precision
from ndcg import calculate_ndcg


# Page settings now come from app.py (one shared app).


# Initialise the existing retrieval system
ir_system = InformationRetrieval()


# Load relevance judgements
csv_path = (
    Path(__file__).parent /
    "qrels_test_set_relevence_judged_by_opus_claude.csv"
)

relevance_data = pd.read_csv(csv_path)


# Create relevance lookup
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
page_header("w4_comparison", "Precision@5 vs nDCG@5 Comparison")

st.write(
    "Compare the retrieval system's performance using "
    "Precision@5 and nDCG@5 across all five assignment queries."
)


# Run comparison
if st.button("Compare Precision@5 and nDCG@5"):

    comparison_results = []

    for query_id, query in queries.items():

        # Retrieve the top five documents once
        results = ir_system.search(query, top_k=5)

        # Collect relevance scores
        relevance_scores = []

        for result in results:

            document_id = result["id"]

            relevance = relevance_lookup.get(
                (query_id, document_id), 0
            )

            relevance_scores.append(relevance)

        # Get all 24 relevance judgements
        ideal_relevance_scores = relevance_data[
            relevance_data["query_id"] == query_id
        ]["relevance"].tolist()

        # Calculate Precision@5
        precision = calculate_precision(
            relevance_scores, 5
        )

        # Calculate nDCG@5
        ndcg = calculate_ndcg(
            relevance_scores,
            5,
            ideal_relevance_scores
        )

        # Store comparison results
        comparison_results.append({
            "Query": query_id,
            "Precision@5": round(precision, 4),
            "Precision (%)": round(precision * 100, 2),
            "nDCG@5": round(ndcg, 4),
            "nDCG (%)": round(ndcg * 100, 2)
        })

    # Create comparison dataframe
    comparison_df = pd.DataFrame(comparison_results)

    # Display comparison table
    st.subheader("Evaluation Comparison")

    st.dataframe(
        comparison_df,
        use_container_width=True,
        hide_index=True
    )

    # Display individual query comparisons
    st.subheader("Individual Query Results")

    for _, row in comparison_df.iterrows():

        st.write(f"**{row['Query']}**")

        col1, col2 = st.columns(2)

        with col1:
            st.metric(
                "Precision@5",
                f"{row['Precision (%)']:.2f}%"
            )

        with col2:
            st.metric(
                "nDCG@5",
                f"{row['nDCG (%)']:.2f}%"
            )

        st.divider()
