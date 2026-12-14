from web_crawler import (
    SEARCH_QUERIES,
    search_web,
    collect_web_documents
)

from web_retrieval import WebInformationRetrieval


if __name__ == "__main__":

    # Select the first research question
    query_id = "Q1"
    query = SEARCH_QUERIES[query_id]

    # Search Google for webpages matching the question
    search_results = search_web(query)

    # Collect up to five usable webpages
    documents = collect_web_documents(
        search_results,
        query_id,
        query
    )

    # Check whether any documents were collected
    if documents:

        # Initialise the web information retrieval system
        retrieval = WebInformationRetrieval(documents)

        # Rank the collected documents against the research question
        ranked_results = retrieval.search(query, top_k=5)

        # Display the ranked search results
        print("\nRanked Search Results:\n")

        for position, result in enumerate(ranked_results, start=1):

            print(f"Rank: {position}")
            print(f"Title: {result['title']}")
            print(f"Source: {result['source']}")
            print(f"URL: {result['url']}")
            print(f"Similarity Score: {result['score']:.4f}")
            print("-" * 60)

    else:

        # Display a message if no documents were collected
        print("No usable webpages were collected.")
