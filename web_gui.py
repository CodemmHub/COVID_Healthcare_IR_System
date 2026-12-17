
import streamlit as st
import pandas as pd

# Import the integrated web retrieval system.
from web_system import WebInformationRetrievalSystem


# Configure the Streamlit application.
st.set_page_config(
    page_title="COVID-19 Healthcare Information Retrieval",
    page_icon=None,
    layout="wide"
)


# Store the exact five assignment queries.
# Keep their wording identical to the original IR project.
QUERIES = {
    "Q1": (
        "Does dexamethasone reduce mortality and mechanical "
        "ventilation duration in patients with acute "
        "respiratory distress syndrome (ARDS)?"
    ),
    "Q2": (
        "What are the benefits and risks of corticosteroid "
        "treatment in patients with severe COVID-19 pneumonia?"
    ),
    "Q3": (
        "Can oral prednisone prevent hospitalization in patients "
        "with mild COVID-19 pneumonia treated as outpatients?"
    ),
    "Q4": (
        "Is remdesivir effective in reducing the time to clinical "
        "improvement in hospitalized adults with severe COVID-19?"
    ),
    "Q5": (
        "Are corticosteroids effective and safe for treating "
        "elderly patients with COVID-19?"
    )
}


# Convert the GUI profile names into backend profile values.
PROFILE_MAPPING = {
    "Patient/Public": "patient",
    "Clinician": "clinician",
    "Researcher": "researcher"
}


# Load the retrieval system once and reuse it during reruns.
@st.cache_resource
def load_retrieval_system():
    return WebInformationRetrievalSystem()


# Initialise the search and recommendation engines.
try:
    system = load_retrieval_system()

except Exception as error:
    st.error(f"Could not initialise the retrieval system: {error}")
    st.stop()


# Store search information between Streamlit reruns.
if "search_results" not in st.session_state:
    st.session_state.search_results = []

if "selected_query_id" not in st.session_state:
    st.session_state.selected_query_id = None

if "selected_profile" not in st.session_state:
    st.session_state.selected_profile = "Patient/Public"

if "selected_article_id" not in st.session_state:
    st.session_state.selected_article_id = None


# Create a lookup for accessing articles by their IDs.
documents_by_id = {
    document["id"]: document
    for document in system.documents
}




st.title("COVID-19 Healthcare Information Retrieval")

st.write(
    "Search healthcare articles and explore related research "
    "using the predefined assignment queries."
)

# Display the number of documents in the collection.
st.caption(
    f"Document collection: {len(system.documents)} articles loaded."
)




st.subheader("Search Articles")

# Users can pick one of the five assignment queries (these have relevance
# judgements, so results can be checked) or type their own search.
query_mode = st.radio(
    "Query type:",
    ["Assignment query", "Your own search"],
    horizontal=True
)

if query_mode == "Assignment query":

    query_ids = list(QUERIES.keys())

    selected_query_id = st.selectbox(
        "Select an assignment query:",
        query_ids,
        format_func=lambda query_id: (
            f"{query_id}: {QUERIES[query_id]}"
        )
    )

    selected_query = QUERIES[selected_query_id]

else:

    selected_query = st.text_input(
        "Type your search:",
        placeholder="e.g. remdesivir in pregnant patients"
    )

    # Free-text searches have no query ID
    selected_query_id = "Own search"


# Allow users to select a ranking profile and result limit.
profile_col, limit_col = st.columns(2)

with profile_col:
    user_profile = st.selectbox(
        "Select user profile:",
        [
            "Patient/Public",
            "Clinician",
            "Researcher"
        ]
    )

with limit_col:
    top_k = st.selectbox(
        "Number of search results:",
        [5, 10, 15, 20],
        index=1
    )


# Run the search using the selected original assignment query.
if st.button("Search Articles", type="primary"):

    try:
        # Retrieve ranked articles using the selected profile.
        results = system.search(
            query=selected_query,
            top_k=top_k,
            user_profile=PROFILE_MAPPING[user_profile]
        )

        # Save the search results for later display.
        st.session_state.search_results = results
        st.session_state.selected_query_id = selected_query_id
        st.session_state.selected_profile = user_profile

        # Reset the selected article when a new search is performed.
        st.session_state.selected_article_id = None

    except Exception as error:
        st.error(f"Search failed: {error}")



if st.session_state.search_results:

    results = st.session_state.search_results

    st.divider()

    st.subheader("Ranked Search Results")

    # Display the query ID and selected user profile.
    st.write(
        f"**Query ID:** {st.session_state.selected_query_id}"
    )

    st.write(
        f"**User profile:** {st.session_state.selected_profile}"
    )

    st.success(
        f"Found {len(results)} matching articles."
    )

    # Prepare the search results for tabular display.
    results_table = []

    for rank, result in enumerate(results, start=1):

        # Identify the article's peer-review status.
        peer_reviewed = result.get("peer_reviewed")

        if peer_reviewed is True:
            review_status = "Peer-reviewed"

        elif peer_reviewed is False:
            review_status = "PREPRINT"

        else:
            review_status = "Unknown"

        # Handle missing citation information.
        citations = result.get("citation_count")

        if citations is None:
            citations = "Unknown"

        # Handle missing publication years.
        year = result.get("publication_date") or "Unknown"

        # Store the information needed for the results table.
        results_table.append({
            "Rank": rank,
            "Article ID": result.get("id"),
            "Title": result.get("title"),
            "Final Score": round(result.get("score", 0), 4),
            "Text Relevance": round(
                result.get("relevance_score", 0), 4
            ),
            "Review Status": review_status,
            "Citations": citations,
            "Year": year
        })

    # Display ranked articles in a table.
    st.dataframe(
        pd.DataFrame(results_table),
        width="stretch",
        hide_index=True
    )




    st.divider()

    st.subheader("Article Details")

    # Create labels for selecting a retrieved article.
    article_options = {
        f"{rank}. {result.get('title', 'Untitled')} "
        f"({result.get('id')})": result.get("id")
        for rank, result in enumerate(results, start=1)
    }

    selected_article_label = st.selectbox(
        "Select an article to view its details:",
        list(article_options.keys()),
        key="search_article_selection"
    )

    selected_article_id = article_options[
        selected_article_label
    ]

    st.session_state.selected_article_id = selected_article_id

    # Retrieve the complete document from the collection.
    selected_document = documents_by_id.get(
        selected_article_id
    )

    if selected_document:

        # Divide article metadata into two columns.
        detail_col1, detail_col2 = st.columns(2)

        with detail_col1:

            st.write(
                "**Article ID:**",
                selected_document.get("id")
            )

            st.write(
                "**Publication year:**",
                selected_document.get("publication_date") or "Unknown"
            )

            st.write(
                "**Publisher:**",
                selected_document.get("publisher") or "Unknown"
            )

        with detail_col2:

            citations = selected_document.get("citation_count")

            st.write(
                "**Citation count:**",
                citations if citations is not None else "Unknown"
            )

            st.write(
                "**Publication type:**",
                selected_document.get("publication_type") or "Unknown"
            )

            # Clearly distinguish preprints from peer-reviewed articles.
            if selected_document.get("peer_reviewed") is True:
                st.success("Peer-reviewed article")

            elif selected_document.get("peer_reviewed") is False:
                st.warning("PREPRINT - Not peer-reviewed")

            else:
                st.info("Peer-review status unknown")

        # Provide access to the original article webpage.
        article_url = selected_document.get("url")

        if article_url:
            st.link_button(
                "Open Original Article",
                article_url
            )

        # Allow users to expand and read the article content.
        with st.expander("Read Article Content"):

            st.write(
                selected_document.get(
                    "content",
                    "No article content available."
                )
            )


        st.divider()

        st.subheader("Related Articles")

        st.caption(
            "Recommendations use content similarity and "
            "website hyperlink connections."
        )

        try:
            # Retrieve related articles for the selected document.
            related_results = system.get_related_articles(
                article_id=selected_article_id,
                top_k=5
            )

            if related_results:

                # Prepare recommendation information for display.
                related_table = []

                for rank, related in enumerate(
                    related_results,
                    start=1
                ):

                    related_table.append({
                        "Rank": rank,
                        "Article ID": related["id"],
                        "Title": related["title"],
                        "Content Similarity": round(
                            related["content_score"], 4
                        ),
                        "Website Link Score": round(
                            related["link_score"], 4
                        ),
                        "Combined Score": round(
                            related["score"], 4
                        )
                    })

                # Display the related article recommendations.
                st.dataframe(
                    pd.DataFrame(related_table),
                    width="stretch",
                    hide_index=True
                )

                # Allow users to select a recommendation.
                related_options = {
                    f"{rank}. {related['title']} "
                    f"({related['id']})": related
                    for rank, related in enumerate(
                        related_results,
                        start=1
                    )
                }

                selected_related_label = st.selectbox(
                    "Select a related article:",
                    list(related_options.keys()),
                    key="related_article_selection"
                )

                selected_related = related_options[
                    selected_related_label
                ]

                # Display a link to the selected recommendation.
                st.link_button(
                    "Open Selected Related Article",
                    selected_related["url"]
                )

                st.write(
                    "**Recommendation reason:**",
                    selected_related["reason"]
                )

            else:
                st.info("No related articles were found.")

        except Exception as error:
            st.error(
                f"Could not retrieve related articles: {error}"
            )


# Display an instruction before the first search.
else:
    st.info(
        "Select one of the five assignment queries and a user "
        "profile, then click Search Articles."
    )



st.divider()

st.caption(
    "COVID-19 Healthcare Information Retrieval System | "
    "Web-Based Retrieval"
)
