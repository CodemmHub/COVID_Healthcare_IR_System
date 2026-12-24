
"""
Trains a pairwise Logistic Regression model using TREC-COVID.
The existing 54-article collection is reserved for final evaluation.
"""

import json
import random
import re

from sklearn.metrics.pairwise import cosine_similarity
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from web_preprocessing import preprocess_web_text

# Project paths
PROJECT_ROOT = Path(__file__).parent

DATA_DIR = PROJECT_ROOT / "training_data" / "trec_covid"
MODEL_DIR = PROJECT_ROOT / "models"

CORPUS_FILE = DATA_DIR / "corpus.jsonl"
QUERIES_FILE = DATA_DIR / "queries.jsonl"
QRELS_FILE = DATA_DIR / "qrels" / "test.tsv"

MODEL_FILE = MODEL_DIR / "pairwise_ranker.joblib"

# Reproducibility
RANDOM_SEED = 42

random.seed(RANDOM_SEED)
np.random.seed(RANDOM_SEED)


def load_training_data():
    """
    Load TREC-COVID queries, relevance judgements
    and only the articles that have relevance judgements.
    """

    print("Loading TREC-COVID relevance judgements...")

    qrels = pd.read_csv(QRELS_FILE, sep="\t")

    # Standardise IDs
    qrels["query-id"] = qrels["query-id"].astype(str)
    qrels["corpus-id"] = qrels["corpus-id"].astype(str)

    # Exclude uncertain/unusable relevance labels
    qrels = qrels[qrels["score"].isin([0, 1, 2])].copy()

    qrels["score"] = qrels["score"].astype(int)

    print("Loading TREC-COVID queries...")

    queries = {}

    with open(QUERIES_FILE, "r", encoding="utf-8") as file:

        for line in file:

            record = json.loads(line)

            queries[str(record["_id"])] = record["text"]

    # Only load articles that have relevance judgements.
    # This avoids keeping the entire corpus in memory.
    required_ids = set(qrels["corpus-id"])

    print("Loading judged articles...")

    documents = {}

    with open(CORPUS_FILE, "r", encoding="utf-8") as file:

        for line in file:

            record = json.loads(line)

            doc_id = str(record["_id"])

            if doc_id in required_ids:

                documents[doc_id] = {
                    "id": doc_id,
                    "title": record.get("title", ""),
                    "text": record.get("text", ""),
                    "metadata": record.get("metadata", {})
                }

    missing_ids = required_ids - set(documents)

    if missing_ids:
        raise ValueError(
            f"{len(missing_ids)} judged articles are missing from the corpus."
        )

    missing_queries = set(qrels["query-id"]) - set(queries)

    if missing_queries:
        raise ValueError(
            f"Missing queries: {sorted(missing_queries)}"
        )

    print("\nTREC-COVID data loaded successfully.")
    print("Queries:", len(queries))
    print("Judged articles:", len(documents))
    print("Relevance judgements:", len(qrels))

    return documents, queries, qrels
def build_tfidf_index(documents):
    """
    Build a TF-IDF index using the judged TREC-COVID documents.
    Uses the existing project preprocessing function.
    """

    print("\nBuilding TREC-COVID TF-IDF index...")

    document_ids = list(documents.keys())

    document_texts = [
        f"{documents[doc_id]['title']} {documents[doc_id]['text']}"
        for doc_id in document_ids
    ]

    vectorizer = TfidfVectorizer(
        tokenizer=preprocess_web_text,
        preprocessor=None,
        token_pattern=None,
        lowercase=False,
        max_features=100000
    )

    document_matrix = vectorizer.fit_transform(document_texts)

    print("TF-IDF index created.")
    print("Indexed documents:", len(document_ids))
    print("Vocabulary size:", len(vectorizer.vocabulary_))

    return document_ids, vectorizer, document_matrix
def extract_features(query, document, vectorizer):
    """
    Extract query-document features for pairwise ranking.
    """

    title = document.get("title", "")
    text = document.get("text", document.get("content", ""))

    full_text = f"{title} {text}"

    # Preprocess query and document consistently
    query_tokens = preprocess_web_text(query)
    document_tokens = preprocess_web_text(full_text)
    title_tokens = preprocess_web_text(title)

    query_processed = " ".join(query_tokens)
    document_processed = " ".join(document_tokens)
    title_processed = " ".join(title_tokens)

    # 1. TF-IDF similarity
    vectors = vectorizer.transform([
        query_processed,
        document_processed
    ])

    similarity = cosine_similarity(
        vectors[0:1],
        vectors[1:2]
    )[0][0]

    # 2. Query term coverage
    query_terms = set(query_tokens)
    document_terms = set(document_tokens)

    coverage = (
        len(query_terms & document_terms) / len(query_terms)
        if query_terms else 0.0
    )

    # 3. Title similarity
    title_vectors = vectorizer.transform([
        query_processed,
        title_processed
    ])

    title_similarity = cosine_similarity(
        title_vectors[0:1],
        title_vectors[1:2]
    )[0][0]

    # 4. Document length
    document_length = np.log1p(len(document_tokens))

    length_feature = min(document_length / 10, 1.0)

    return np.array([
        similarity,
        coverage,
        title_similarity,
        length_feature
    ], dtype=float)


def generate_training_pairs(
    documents,
    queries,
    qrels,
    vectorizer,
    max_pairs_per_query=1000
):
    """
    Generate sampled pairwise training examples.

    Higher-relevance documents are preferred over
    lower-relevance documents.
    """

    print("\nGenerating pairwise training examples...")

    X_pairs = []
    y_pairs = []

    for query_id, query in queries.items():

        query_judgements = qrels[
            qrels["query-id"] == query_id
        ]

        judged = list(zip(
            query_judgements["corpus-id"].tolist(),
            query_judgements["score"].tolist()
        ))

        # Only consider documents with different grades
        sampled_pairs = set()
        attempts = 0
        max_attempts = max_pairs_per_query * 20

        while (
            len(sampled_pairs) < max_pairs_per_query
            and attempts < max_attempts
        ):

            attempts += 1

            index_a, index_b = random.sample(
                range(len(judged)), 2
            )

            doc_a, grade_a = judged[index_a]
            doc_b, grade_b = judged[index_b]

            if grade_a == grade_b:
                continue

            sampled_pairs.add(
                tuple(sorted((index_a, index_b)))
                )
        # Cache features for documents used in sampled pairs
        used_indices = {
            index
            for pair in sampled_pairs
            for index in pair
        }

        feature_cache = {}

        for index in used_indices:

            doc_id, _ = judged[index]

            feature_cache[index] = extract_features(
                query,
                documents[doc_id],
                vectorizer
            )

        # Generate positive and reverse examples
        for index_a, index_b in sampled_pairs:

            doc_a, grade_a = judged[index_a]
            doc_b, grade_b = judged[index_b]

            features_a = feature_cache[index_a]
            features_b = feature_cache[index_b]

            if grade_a > grade_b:
                difference = features_a - features_b
            else:
                difference = features_b - features_a

            X_pairs.append(difference)
            y_pairs.append(1)

            X_pairs.append(-difference)
            y_pairs.append(0)

        print(
            f"Query {query_id}: "
            f"{len(sampled_pairs)} document pairs"
        )

    X_pairs = np.asarray(X_pairs, dtype=float)
    y_pairs = np.asarray(y_pairs, dtype=int)

    print("\nPairwise examples generated:", len(X_pairs))

    return X_pairs, y_pairs

def train_pairwise_model(X_pairs, y_pairs):
    """
    Train the pairwise Logistic Regression ranking model.
    """

    print("\nTraining pairwise Logistic Regression model...")

    model = LogisticRegression(
        max_iter=1000,
        random_state=RANDOM_SEED
    )

    model.fit(X_pairs, y_pairs)

    print("Pairwise model trained successfully.")

    print(
        "Training accuracy:",
        round(model.score(X_pairs, y_pairs), 4)
    )

    return model

def save_model(model, vectorizer):
    """
    Save the trained model and its TF-IDF vectorizer.
    """

    MODEL_DIR.mkdir(parents=True, exist_ok=True)

    model_bundle = {
        "model": model,
        "vectorizer": vectorizer,
        "feature_names": [
            "tfidf_similarity",
            "query_term_coverage",
            "title_similarity",
            "document_length"
        ]
    }

    joblib.dump(model_bundle, MODEL_FILE)

    print("\nModel saved successfully:")
    print(MODEL_FILE)

if __name__ == "__main__":

    print("=" * 60)
    print("WEEK 6: PAIRWISE LEARNING-TO-RANK")
    print("=" * 60)

    # Step 1: Load TREC-COVID training data
    documents, queries, qrels = load_training_data()

    # Step 2: Build the training TF-IDF index
    document_ids, vectorizer, document_matrix = build_tfidf_index(
        documents
    )

    # Step 3: Generate pairwise training examples
    X_pairs, y_pairs = generate_training_pairs(
        documents,
        queries,
        qrels,
        vectorizer
    )

    # Step 4: Train the ranking model
    model = train_pairwise_model(
        X_pairs,
        y_pairs
    )

    # Step 5: Save the trained model
    save_model(model, vectorizer)

    print("\n" + "=" * 60)
    print("PAIRWISE TRAINING COMPLETE")
    print("=" * 60)
