"""
Text for the app in one place: team, page descriptions and links.

Why this file exists: every page shows a short header saying which week and
report chapter it belongs to, and why it is in the system.
Keeping that text here (and not inside each page) means one file to edit
when page text or a link changes, and the pages stay focused on their logic.
"""

# ---------------------------------------------------------------------------
# Links shown on the Home and About pages.
# ---------------------------------------------------------------------------
LINKS = {
    "GitHub repository": "https://github.com/CodemmHub/COVID_Healthcare_IR_System",
    "Emulated article website (crawler seed)": "http://irteam.nabindahal.info.np/",
}

COURSE = "CS 3308 Information Retrieval, University of the People"
TITLE = "Designing and Evaluating a Real-World Information Retrieval System"

# ---------------------------------------------------------------------------
# Team: names only (no roles, no student IDs), because the app is public
# and the report's contribution log already records who did what.
# ---------------------------------------------------------------------------
TEAM = [
    "Liz Skomorokhova",
    "Michael Ramsden",
    "Manoj Mathangadeera",
    "Nabin Dahal",
    "Yusuf Babatunde Muftaudeen",
    "J Cima Davis",
]

# ---------------------------------------------------------------------------
# One entry per page: what it shows and why it is part of the system.
# ---------------------------------------------------------------------------
PAGES = {
    "w4_precision": {
        "week": "Week 4", "chapter": "Chapter 2",
        "what": "Precision@5 for each assignment query on the first 24 articles.",
        "why": "Precision@5 tells us how many of the first five results are relevant, "
               "which is what a busy reader actually looks at.",
    },
    "w4_ndcg": {
        "week": "Week 4", "chapter": "Chapter 2",
        "what": "nDCG@5 for each query, using the graded judgements (0, 1, 2).",
        "why": "nDCG rewards putting the most relevant articles at the very top, "
               "so it separates a good ranking from one that is merely okay.",
    },
    "w4_comparison": {
        "week": "Week 4", "chapter": "Chapter 2",
        "what": "Precision@5 and nDCG@5 side by side for every query.",
        "why": "Shows why we report both metrics: two rankings can tie on one and differ on the other.",
    },
    "w4_rankers": {
        "week": "Week 4", "chapter": "Chapter 2",
        "what": "Offline comparison of two ranking strategies: TF-IDF and BM25.",
        "why": "The online experiment needs two rankers to compare. This is the offline check first.",
    },
    "w4_interleaving": {
        "week": "Week 4", "chapter": "Chapter 2",
        "what": "A simulated online experiment using team-draft interleaving.",
        "why": "Interleaving finds the better ranker with far fewer users than an A/B test.",
    },
    "w4_fairness": {
        "week": "Week 4", "chapter": "Chapter 2",
        "what": "Exposure versus merit for each patient group (adult, elderly, children).",
        "why": "Detects the fairness issue we found: relevant evidence about elderly patients "
               "gets less top-5 exposure than it deserves.",
    },
    "w5_search": {
        "week": "Week 5", "chapter": "Chapter 3",
        "what": "Search the 54 crawled articles as a Patient, Clinician or Researcher, "
                "and explore related articles.",
        "why": "This is the full infrastructure: crawled pages, a TF-IDF index, "
               "role-based ranking and link-based recommendations.",
    },
    "w5_roles": {
        "week": "Week 5", "chapter": "Chapter 3",
        "what": "The Week 4 measures run for each user role on the 54 articles.",
        "why": "Checks that personalising the ranking does not cost too much relevance or fairness.",
    },
    "w6_ltr_app": {
        "week": "Week 6", "chapter": "Chapter 4",
        "what": "Compare role-weighted TF-IDF with the pairwise learning-to-rank model for any query.",
        "why": "Lets you see where the learned model moves articles up or down.",
    },
    "w6_ltr_eval": {
        "week": "Week 6", "chapter": "Chapter 4",
        "what": "Learned ranking versus plain TF-IDF and the Patient ranking on the five judged queries, "
                "plus the weight the model gives each feature.",
        "why": "Shows whether learning from TREC-COVID judgements beats hand-set weights, and why.",
    },
    "w6_rewriting": {
        "week": "Week 6", "chapter": "Chapter 4",
        "what": "Add words to a query and see Precision@5, nDCG@5 and fairness change.",
        "why": "Query rewriting is our fix for the elderly fairness issue from Week 4: "
               "many relevant articles say 'older' instead of 'elderly'.",
    },
    "w6_cache": {
        "week": "Week 6", "chapter": "Chapter 4",
        "what": "Time the same search with and without the result cache.",
        "why": "Caching is our efficiency method: repeated searches skip all the scoring work.",
    },
}
