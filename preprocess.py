"""
preprocess.py
-------------
Text cleaning and preprocessing utilities for TruthLens.

Deliberately self-contained (no NLTK corpus downloads required) so the
project runs immediately on any machine, including offline lab computers.
"""

import re

# A standard English stopword list (no external download needed)
STOPWORDS = {
    "a", "about", "above", "after", "again", "against", "all", "am", "an", "and",
    "any", "are", "aren't", "as", "at", "be", "because", "been", "before", "being",
    "below", "between", "both", "but", "by", "can", "couldn't", "did", "didn't",
    "do", "does", "doesn't", "doing", "don't", "down", "during", "each", "few",
    "for", "from", "further", "had", "hadn't", "has", "hasn't", "have", "haven't",
    "having", "he", "he'd", "he'll", "he's", "her", "here", "here's", "hers",
    "herself", "him", "himself", "his", "how", "how's", "i", "i'd", "i'll", "i'm",
    "i've", "if", "in", "into", "is", "isn't", "it", "it's", "its", "itself",
    "let's", "me", "more", "most", "mustn't", "my", "myself", "no", "nor", "not",
    "of", "off", "on", "once", "only", "or", "other", "ought", "our", "ours",
    "ourselves", "out", "over", "own", "same", "shan't", "she", "she'd", "she'll",
    "she's", "should", "shouldn't", "so", "some", "such", "than", "that", "that's",
    "the", "their", "theirs", "them", "themselves", "then", "there", "there's",
    "these", "they", "they'd", "they'll", "they're", "they've", "this", "those",
    "through", "to", "too", "under", "until", "up", "very", "was", "wasn't", "we",
    "we'd", "we'll", "we're", "we've", "were", "weren't", "what", "what's", "when",
    "when's", "where", "where's", "which", "while", "who", "who's", "whom", "why",
    "why's", "with", "won't", "would", "wouldn't", "you", "you'd", "you'll",
    "you're", "you've", "your", "yours", "yourself", "yourselves",
    "said", "say", "says", "also", "would", "could", "one", "two", "us", "mr",
    "reuters", "according",
}


def clean_text(text: str) -> str:
    """
    Cleans a single piece of text:
    - lowercases
    - removes URLs, HTML tags, emails, punctuation, numbers, extra whitespace
    - removes stopwords and very short tokens
    """
    if not isinstance(text, str):
        return ""

    text = text.lower()
    text = re.sub(r"https?://\S+|www\.\S+", " ", text)      # URLs
    text = re.sub(r"<.*?>", " ", text)                       # HTML tags
    text = re.sub(r"\S+@\S+", " ", text)                     # emails
    text = re.sub(r"[^a-z\s]", " ", text)                    # numbers/punctuation
    text = re.sub(r"\s+", " ", text).strip()                 # extra whitespace

    tokens = [w for w in text.split() if w not in STOPWORDS and len(w) > 2]

    return " ".join(tokens)


def preprocess_dataframe(df, text_column="text"):
    """
    Applies clean_text to an entire DataFrame column and
    returns the DataFrame with a new 'clean_text' column.
    """
    df = df.copy()
    df["clean_text"] = df[text_column].apply(clean_text)
    return df
