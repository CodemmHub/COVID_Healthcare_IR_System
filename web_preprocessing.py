
import re
import nltk

from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize


# Download required NLTK resources if they are missing
nltk_resources = {
    "tokenizers/punkt": "punkt",
    "tokenizers/punkt_tab": "punkt_tab",
    "corpora/stopwords": "stopwords"
}

# Check whether the required NLTK resources are available
for resource_path, resource_name in nltk_resources.items():

    try:
        nltk.data.find(resource_path)

    except LookupError:
        nltk.download(resource_name, quiet=True)


def preprocess_web_text(text):

    # Step 1: Convert text to lowercase
    text = text.lower()

    # Step 2: Replace hyphens with spaces
    text = re.sub(
        r"[\-\u2010\u2011\u2012\u2013\u2014]",
        " ",
        text
    )

    # Step 3: Remove punctuation but preserve numbers
    text = re.sub(r"[^a-z0-9\s]", "", text)

    # Step 4: Tokenize the text
    tokens = word_tokenize(text)

    # Step 5: Remove English stop words
    stop_words = set(stopwords.words("english"))

    # Preserve negation words because they can change
    # the meaning of healthcare queries.
    negation_words = {
        "no",
        "not",
        "nor",
        "never",
        "without"
    }

    stop_words = stop_words - negation_words

    tokens = [
        word for word in tokens
        if word not in stop_words
    ]

    # Return the cleaned and processed tokens
    return tokens
