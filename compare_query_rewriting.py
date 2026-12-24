
"""
Query Rewriting Comparison

Compares the TF-IDF rankings produced by:
1. The original user query.
2. The expanded medical query.

All documents are included in the rankings, including
documents with zero TF-IDF similarity.

This isolates the effect of query expansion on
TF-IDF similarity.
"""

from web_system import WebInformationRetrievalSystem
from query_rewriting import rewrite_query

from sklearn.metrics.pairwise import cosine_similarity


# Initialise the existing retrieval system
system = WebInformationRetrievalSystem()


# Define sample healthcare queries
queries = [
    "Does aspirin help prevent severe COVID?",
    "Are steroids effective for breathing difficulty?",
    "What are the risks of blood clots in COVID patients?",
    "Can corticosteroids reduce pneumonia inflammation?",
]


# Number of documents in the collection
TOP_K = len(system.search_engine.documents)


def get_ranking(query):
    """
    Calculate TF-IDF similarity scores for all documents.

    Unlike the normal search method, this function
    includes documents with zero similarity.
    """

    # Convert the query into a TF-IDF vector
    query_vector = system.search_engine.vectorizer.transform(
        [query]
    )

    # Calculate cosine similarity against all documents
    similarity_scores = cosine_similarity(
        query_vector,
        system.search_engine.tfidf_matrix
    ).flatten()

    # Sort documents from highest to lowest similarity
    ranked_indices = similarity_scores.argsort()[::-1]

    # Build the complete ranked document list
    results = []

    for index in ranked_indices:

        document = system.search_engine.documents[index]

        results.append({
            "id": document["id"],
            "title": document["title"],
            "score": float(similarity_scores[index])
        })

    return results


def get_original_ranking(query):
    """
    Rank documents using the original user query.
    """

    return get_ranking(query)


def get_expanded_ranking(query):
    """
    Expand the original query using medical synonyms,
    then rank documents using the expanded query.
    """

    original_query, expanded_query = rewrite_query(query)

    print("\nEXPANDED QUERY:")
    print(expanded_query)

    return get_ranking(expanded_query)


# Compare original and expanded query rankings
for query in queries:

    print("\n" + "=" * 80)
    print("ORIGINAL QUERY:", query)

    # Generate both rankings
    original_results = get_original_ranking(query)

    expanded_results = get_expanded_ranking(query)

    # Display the original TF-IDF ranking
    print("\nORIGINAL TF-IDF RANKING")

    for rank, result in enumerate(original_results, start=1):

        print(
            f"{rank}. {result['title']} "
            f"(Score: {result['score']:.4f})"
        )

    # Display the expanded TF-IDF ranking
    print("\nEXPANDED TF-IDF RANKING")

    for rank, result in enumerate(expanded_results, start=1):

        print(
            f"{rank}. {result['title']} "
            f"(Score: {result['score']:.4f})"
        )

    # Extract document IDs from both rankings
    original_ids = [
        result["id"] for result in original_results
    ]

    expanded_ids = [
        result["id"] for result in expanded_results
    ]

    # Compare the ranking positions of each document
    print("\nRANKING COMPARISON")

    for doc_id in dict.fromkeys(original_ids + expanded_ids):

        # Find the document's original ranking position
        original_position = (
            original_ids.index(doc_id) + 1
            if doc_id in original_ids else None
        )

        # Find the document's expanded ranking position
        expanded_position = (
            expanded_ids.index(doc_id) + 1
            if doc_id in expanded_ids else None
        )

        # Calculate the change in ranking position
        if original_position is not None and expanded_position is not None:

            rank_change = original_position - expanded_position

            if rank_change > 0:
                movement = f"Moved up {rank_change} positions"

            elif rank_change < 0:
                movement = f"Moved down {abs(rank_change)} positions"

            else:
                movement = "No change"

        else:
            movement = "Document missing from one ranking"

        print(
            f"Document {doc_id}: "
            f"Original rank = {original_position}, "
            f"Expanded rank = {expanded_position}, "
            f"{movement}"
        )
