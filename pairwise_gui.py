
import streamlit as st
import joblib
import numpy as np
import pandas as pd
import time

from pathlib import Path
from train_pairwise import extract_features
from web_system import WebInformationRetrievalSystem
from week4_config import QUERIES


PROJECT_ROOT = Path(__file__).parent
MODEL_FILE = PROJECT_ROOT / "models" / "pairwise_ranker.joblib"


st.set_page_config(
    page_title="Pairwise LTR - COVID-19 Healthcare IR",
    page_icon="🧬",
    layout="wide"
)


@st.cache_resource
def load_system():

    system = WebInformationRetrievalSystem()

    bundle = joblib.load(MODEL_FILE)

    model = bundle["model"]
    vectorizer = bundle["vectorizer"]

    return system, model, vectorizer


system, pairwise_model, pairwise_vectorizer = load_system()


st.title("COVID-19 Healthcare Information Retrieval")

st.write(
    "Compare profile-weighted TF-IDF retrieval with "
    "Pairwise Learning-to-Rank."
)

st.caption(
    f"Document collection: {len(system.documents)} articles loaded."
)

st.divider()


st.subheader("Search Articles")

search_mode = st.radio(
    "Choose a query method:",
    options=[
        "Select an existing query",
        "Enter your own query"
    ],
    horizontal=True
)

if search_mode == "Select an existing query":

    selected_query_id = st.selectbox(
        "Select Evaluation Query",
        options=list(QUERIES.keys()),
        format_func=lambda query_id: (
            f"{query_id}: {QUERIES[query_id]}"
        )
    )

    query = QUERIES[selected_query_id]

    st.info(f"Selected query: {query}")

else:

    query = st.text_input(
        "Enter your healthcare query:",
        placeholder=(
            "e.g. Does dexamethasone reduce mortality "
            "in severe COVID-19?"
        )
    )


col1, col2 = st.columns(2)

with col1:

    user_profile = st.selectbox(
        "Select User Profile",
        options=["patient", "clinician", "researcher"],
        format_func=lambda profile: {
            "patient": "Patient / Public",
            "clinician": "Clinician",
            "researcher": "Researcher"
        }[profile]
    )

with col2:

    top_k = st.selectbox(
        "Number of Results",
        options=[5, 10, 15, 20],
        index=0
    )


search_button = st.button(
    "Search Articles",
    type="primary",
    use_container_width=True
)

st.divider()


def rank_documents_pairwise(query, documents, model, vectorizer):

    document_scores = []

    for document in documents:

        features = extract_features(
            query,
            document,
            vectorizer
        )

        score = float(
            np.dot(model.coef_.ravel(), features)
        )

        document_scores.append({
            "id": str(document["id"]),
            "title": document.get("title", ""),
            "content": document.get("content", ""),
            "url": document.get("url", ""),
            "score": score
        })

    document_scores.sort(
        key=lambda item: item["score"],
        reverse=True
    )

    return document_scores


def rank_documents_tfidf(query, system, top_k, user_profile):

    results = system.search(
        query,
        top_k=top_k,
        user_profile=user_profile
    )

    return [
        {
            "id": str(result["id"]),
            "title": result["title"],
            "content": result["content"],
            "url": result["url"],
            "score": result["score"],
            "relevance_score": result["relevance_score"]
        }
        for result in results
    ]


def calculate_ranking_differences(
    tfidf_results,
    pairwise_results
):

    tfidf_positions = {
        result["id"]: position
        for position, result in enumerate(
            tfidf_results,
            start=1
        )
    }

    pairwise_positions = {
        result["id"]: position
        for position, result in enumerate(
            pairwise_results,
            start=1
        )
    }

    all_ids = set(tfidf_positions) | set(pairwise_positions)

    differences = []

    for doc_id in all_ids:

        tfidf_position = tfidf_positions.get(doc_id)
        pairwise_position = pairwise_positions.get(doc_id)

        differences.append({
            "Document ID": doc_id,
            "TF-IDF Position": tfidf_position,
            "Pairwise LTR Position": pairwise_position,
            "Position Change": (
                tfidf_position - pairwise_position
                if tfidf_position is not None
                and pairwise_position is not None
                else None
            )
        })

    return pd.DataFrame(differences).sort_values(
        "Pairwise LTR Position",
        na_position="last"
    )


def display_related_articles(system, article_id):

    st.subheader("Related Articles")

    st.caption(
        "Recommendations are based on article content similarity "
        "and website hyperlink connections."
    )

    try:

        related_results = system.get_related_articles(
            article_id=article_id,
            top_k=5
        )

        if not related_results:

            st.info(
                "No related articles were found for this article."
            )

            return

        for position, result in enumerate(
            related_results,
            start=1
        ):

            with st.expander(
                f"{position}. {result['title']}"
            ):

                st.caption(
                    f"Article ID: {result['id']}"
                )

                if result.get("url"):

                    st.markdown(
                        f"[Open original article]({result['url']})"
                    )

                col1, col2, col3 = st.columns(3)

                with col1:

                    st.metric(
                        "Content Similarity",
                        f"{result['content_score']:.4f}"
                    )

                with col2:

                    st.metric(
                        "Website Link Score",
                        f"{result['link_score']:.4f}"
                    )

                with col3:

                    st.metric(
                        "Combined Score",
                        f"{result['score']:.4f}"
                    )

                st.write(
                    f"**Recommendation reason:** {result['reason']}"
                )

    except Exception as error:

        st.warning(
            f"Unable to retrieve related articles: {error}"
        )


if search_button:

    if not query or not query.strip():

        st.warning("Please enter a search query.")

    else:

        st.subheader("Search Performance")

        try:

            # Clear the cache before measuring the uncached search.
            system.search_engine.clear_cache()

            # Measure the first, uncached retrieval.
            start_time = time.perf_counter()

            tfidf_uncached = rank_documents_tfidf(
                query,
                system,
                top_k,
                user_profile
            )

            uncached_time = time.perf_counter() - start_time

            # Measure the repeated, cached retrieval.
            start_time = time.perf_counter()

            tfidf_cached = rank_documents_tfidf(
                query,
                system,
                top_k,
                user_profile
            )

            cached_time = time.perf_counter() - start_time

            # Measure Pairwise LTR ranking time.
            start_time = time.perf_counter()

            pairwise_results = rank_documents_pairwise(
                query,
                system.documents,
                pairwise_model,
                pairwise_vectorizer
            )

            pairwise_time = time.perf_counter() - start_time

            pairwise_results = pairwise_results[:top_k]

            # Calculate caching performance.
            time_saved = uncached_time - cached_time

            improvement = (
                (time_saved / uncached_time) * 100
                if uncached_time > 0 else 0
            )

            st.caption(
                f"Selected profile: {user_profile.title()} | "
                f"Results requested: {top_k}"
            )

            col1, col2, col3 = st.columns(3)

            with col1:

                st.metric(
                    "Uncached Search",
                    f"{uncached_time * 1000:.3f} ms",
                    help="First search with an empty cache."
                )

            with col2:

                st.metric(
                    "Cached Search",
                    f"{cached_time * 1000:.3f} ms",
                    help="Repeated search using cached results."
                )

            with col3:

                st.metric(
                    "Time Saved",
                    f"{time_saved * 1000:.3f} ms",
                    delta=f"{improvement:.2f}% faster"
                )

            st.write(
                f"**Pairwise LTR ranking time:** "
                f"{pairwise_time * 1000:.3f} ms"
            )

            st.caption(
                "Cache timings measure the retrieval call. "
                "Pairwise LTR timing measures its document-scoring "
                "and ranking operation."
            )

            st.divider()

            # Display the ranking comparison.
            st.subheader("Ranking Comparison")

            tfidf_col, pairwise_col = st.columns(2)

            with tfidf_col:

                st.markdown("### Profile-weighted TF-IDF")

                st.caption(
                    "TF-IDF relevance combined with profile-based "
                    "metadata signals."
                )

                tfidf_table = pd.DataFrame([
                    {
                        "Rank": position,
                        "Article ID": result["id"],
                        "Title": result["title"],
                        "Score": round(result["score"], 4)
                    }
                    for position, result in enumerate(
                        tfidf_uncached,
                        start=1
                    )
                ])

                st.dataframe(
                    tfidf_table,
                    use_container_width=True,
                    hide_index=True
                )

            with pairwise_col:

                st.markdown("### Pairwise LTR")

                st.caption(
                    "Machine-learned ranking using the trained "
                    "pairwise model."
                )

                pairwise_table = pd.DataFrame([
                    {
                        "Rank": position,
                        "Article ID": result["id"],
                        "Title": result["title"],
                        "Score": round(result["score"], 4)
                    }
                    for position, result in enumerate(
                        pairwise_results,
                        start=1
                    )
                ])

                st.dataframe(
                    pairwise_table,
                    use_container_width=True,
                    hide_index=True
                )

            st.divider()

            # Display changes in article positions.
            st.subheader("Ranking Differences")

            differences = calculate_ranking_differences(
                tfidf_uncached,
                pairwise_results
            )

            if not differences.empty:

                st.caption(
                    "Positive position changes indicate that an "
                    "article moved higher in the Pairwise LTR ranking. "
                    "Negative changes indicate that it moved lower."
                )

                st.dataframe(
                    differences,
                    use_container_width=True,
                    hide_index=True
                )

            else:

                st.info("No ranking differences available.")

            st.divider()

            # Display article details.
            st.subheader("Article Details")

            all_results = {}

            for result in tfidf_uncached + pairwise_results:

                all_results[result["id"]] = result

            article_options = {
                f'{article_id} - {article["title"]}': article_id
                for article_id, article in all_results.items()
            }

            if not article_options:

                st.info("No articles were retrieved.")

            else:

                selected_article = st.selectbox(
                    "Select an article to view:",
                    options=list(article_options.keys())
                )

                selected_id = article_options[selected_article]
                article = all_results[selected_id]

                st.markdown(f"### {article['title']}")

                st.caption(
                    f"Article ID: {article['id']}"
                )

                if article.get("url"):

                    st.markdown(
                        f"[Open original article]({article['url']})"
                    )

                with st.expander(
                    "Read article content",
                    expanded=True
                ):

                    st.write(
                        article.get(
                            "content",
                            "No article content available."
                        )
                    )

                st.divider()

                # Restore Related Articles for the selected article.
                display_related_articles(
                    system,
                    selected_id
                )

        except Exception as error:

            st.error(
                f"An error occurred while running the search: {error}"
            )
