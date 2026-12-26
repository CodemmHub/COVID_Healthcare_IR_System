"""About page: what the project is, who made it, where the data comes from, how to run it."""

import streamlit as st

from app_content import LINKS, TEAM
from app_style import page_head


page_head("University of the People, CS 3308 Information Retrieval", "About this project")

st.markdown(
    "This app is our group project for **CS 3308 Information Retrieval** at the "
    "University of the People. The brief was to design and evaluate a real-world "
    "information retrieval system, and our group chose **healthcare**: helping people "
    "find COVID-19 research that answers their question."
)
st.markdown(
    "What you can do in the app:\n"
    "- **Search** 54 COVID-19 research articles and see related articles for any result.\n"
    "- **Rank for different readers.** Patients, clinicians and researchers get the same "
    "articles in a different order, based on peer review, citations and how recent the article is.\n"
    "- **Compare ranking methods**: plain TF-IDF, BM25, and a model that learned to rank from "
    "expert judgements.\n"
    "- **Check the quality** of the results with Precision@5 and nDCG@5, and run a simulated "
    "online experiment.\n"
    "- **Check fairness**: whether articles about elderly patients get the attention they deserve, "
    "and how adding medical synonyms fixes it.\n"
    "- **Check speed**: how result caching makes repeated searches almost instant."
)

st.subheader("Team")
st.markdown("\n".join(f"- {name}" for name in TEAM))

st.subheader("The data")
st.markdown(
    "The articles come from **TREC-COVID**, a public test collection of COVID-19 research "
    "built for evaluating search systems. We picked 54 articles on COVID-19 treatment "
    "(corticosteroids, dexamethasone, prednisone, remdesivir), including journal papers and "
    "preprints from medRxiv and arXiv."
)
st.markdown(
    "To give the crawler a real web to explore, each article was published as its own web page "
    "on our test website, with its title, abstract, publication year, peer-review status and "
    "citation count. Every page links to related articles, so starting from one seed page the "
    "crawler can follow the links and reach all 54."
)
st.markdown(
    "For testing, every article has a relevance grade for each of our five questions: "
    "0 (not relevant), 1 (partly relevant) or 2 (highly relevant), plus the patient group it "
    "is about (adult, elderly or children), which we use for the fairness check. The learned "
    "ranker is trained separately on the much larger public TREC-COVID judgements."
)

st.subheader("Built with")
st.markdown(
    "Python, Streamlit, scikit-learn (TF-IDF, logistic regression), rank-bm25, NLTK, "
    "Requests and BeautifulSoup (crawler), pandas and joblib."
)

st.subheader("Run it yourself")
st.code(
    "git clone https://github.com/CodemmHub/COVID_Healthcare_IR_System.git\n"
    "cd COVID_Healthcare_IR_System\n"
    "python -m venv venv && source venv/bin/activate\n"
    "pip install -r requirements.txt\n"
    "streamlit run app.py",
    language="bash",
)

st.subheader("Links")
for label, url in LINKS.items():
    st.markdown(f"- [{label}]({url})")
