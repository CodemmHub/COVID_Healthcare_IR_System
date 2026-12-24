
"""
Evaluates the trained pairwise model against
the existing 54-document collection.
"""

import joblib
import numpy as np
import pandas as pd

from train_pairwise import extract_features
from pathlib import Path
from sklearn.metrics.pairwise import cosine_similarity

from web_system import WebInformationRetrievalSystem
from web_preprocessing import preprocess_web_text

from week4_config import QUERIES, TOP_K
from week5_evaluation import load_qrels_54, ndcg_at_k


PROJECT_ROOT = Path(__file__).parent

MODEL_FILE = (
    PROJECT_ROOT / "models" / "pairwise_ranker.joblib"
)
def rank_documents_pairwise(query, documents, model, vectorizer):
    """
    Rank all documents using the trained pairwise model.
    """

    document_scores = []

    for document in documents:

        doc_id = str(document["id"])

        features = extract_features(
            query,
            document,
            vectorizer
        )

        score = float(
            np.dot(model.coef_.ravel(), features)
        )

        document_scores.append((doc_id, score))

    document_scores.sort(
        key=lambda item: item[1],
        reverse=True
    )

    return [doc_id for doc_id, score in document_scores]
    
def evaluate_rankings(system, qrels, model, vectorizer):
    results = []

    rankings = [
        "TF-IDF baseline",
        "Patient ranking",
        "Pairwise LTR"
    ]

    for query_id, query in QUERIES.items():

        # Get relevance judgements for this query
        query_qrels = qrels[
            qrels["query_id"].astype(str) == str(query_id)
        ]

        grades = dict(zip(
            query_qrels["doc_id"].astype(str),
            query_qrels["relevance"]
        ))

        # Pairwise LTR ranking
        pairwise_ids = rank_documents_pairwise(
            query,
            system.documents,
            model,
            vectorizer
        )

        # Existing system ranking
        existing_results = system.search(
            query,
            top_k=len(system.documents),
            user_profile="patient"
        )

        # Patient ranking
        patient_ids = [
            str(result["id"])
            for result in existing_results
        ]

        # Add documents omitted by the search system
        # so all methods use the same candidate set.
        all_ids = [
            str(document["id"])
            for document in system.documents]

        missing_ids = [
            doc_id for doc_id in all_ids
            if doc_id not in patient_ids
        ]

        patient_ids.extend(missing_ids)

        # TF-IDF baseline ranking
        baseline_ids = sorted(
            existing_results,
            key=lambda result: result["relevance_score"],
            reverse=True
        )

        baseline_ids = [
            str(result["id"])
            for result in baseline_ids
        ]

        baseline_ids.extend([
            doc_id for doc_id in all_ids
            if doc_id not in baseline_ids
        ])

        ranking_lists = {
            "TF-IDF baseline": baseline_ids,
            "Patient ranking": patient_ids,
            "Pairwise LTR": pairwise_ids
        }

        for ranking_name in rankings:

            ranked_ids = ranking_lists[ranking_name]

            relevant_in_top_k = sum(
                grades.get(doc_id, 0) > 0
                for doc_id in ranked_ids[:TOP_K]
            )

            precision = relevant_in_top_k / TOP_K

            ndcg = ndcg_at_k(
                ranked_ids,
                grades,
                TOP_K
            )

            results.append({
                "Query": query_id,
                "Ranking": ranking_name,
                "P@5": precision,
                "nDCG@5": ndcg
            })

    return pd.DataFrame(results)

def main():

    print("Loading trained pairwise model...")

    bundle = joblib.load(MODEL_FILE)

    model = bundle["model"]
    vectorizer = bundle["vectorizer"]

    print("Pairwise model loaded successfully.")

    print("\nInitialising the existing retrieval system...")

    system = WebInformationRetrievalSystem()

    print(f"Documents loaded: {len(system.documents)}")

    print("\nLoading relevance judgements...")

    qrels = load_qrels_54()

    print(f"Relevance judgements loaded: {len(qrels)}")

    print("\nEvaluating ranking methods...")

    results = evaluate_rankings(
        system,
        qrels,
        model,
        vectorizer
    )

    print("\nPER-QUERY RESULTS")
    print("=" * 60)

    print(
        results.to_string(
            index=False,
            float_format=lambda value: f"{value:.4f}"
        )
    )

    print("\nAVERAGE RESULTS")
    print("=" * 60)

    summary = results.groupby("Ranking")[
        ["P@5", "nDCG@5"]
    ].mean()

    print(
        summary.to_string(
            float_format=lambda value: f"{value:.4f}"
        )
    )

    output_file = PROJECT_ROOT / "pairwise_evaluation_results.csv"

    results.to_csv(output_file, index=False)

    print(f"\nResults saved to: {output_file}")


if __name__ == "__main__":
    main()