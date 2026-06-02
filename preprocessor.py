"""
core/preprocessor.py — NLP Text Preprocessing Module
======================================================
Author : Anas Dhafer Alzahrani
GitHub : https://github.com/Rflx9
Email  : anaas123190@gmail.com
------------------------------------------------------
Handles all text preprocessing steps before intent classification:
  - Tokenization
  - Lowercasing
  - Punctuation removal
  - Stopword removal
  - Stemming / Lemmatization
  - Bag-of-Words vectorization
"""

import re
import string
import logging
from typing import List, Dict, Set

import nltk
from nltk.stem import PorterStemmer
from nltk.tokenize import word_tokenize
from nltk.corpus import stopwords

logger = logging.getLogger(__name__)


def download_nltk_resources():
    """
    Silently download required NLTK data if not already present.
    Called once at startup.
    """
    resources = [
        ("tokenizers/punkt",        "punkt"),
        ("corpora/stopwords",       "stopwords"),
        ("tokenizers/punkt_tab",    "punkt_tab"),
    ]
    for path, name in resources:
        try:
            nltk.data.find(path)
        except LookupError:
            logger.info(f"Downloading NLTK resource: {name}")
            nltk.download(name, quiet=True)


# Download resources on module import
download_nltk_resources()


class TextPreprocessor:
    """
    NLP text preprocessing pipeline.

    Transforms raw user input into a clean, normalized form
    suitable for intent classification.

    Example:
        >>> preprocessor = TextPreprocessor()
        >>> tokens = preprocessor.tokenize("How do I register for courses?")
        >>> # ['how', 'do', 'i', 'regist', 'for', 'cours']
    """

    def __init__(self, use_stemming: bool = True, remove_stopwords: bool = True):
        """
        Initialize the preprocessor.

        Args:
            use_stemming (bool):       Apply Porter stemming. Default True.
            remove_stopwords (bool):   Remove English stopwords. Default True.
        """
        self.use_stemming       = use_stemming
        self.remove_stopwords   = remove_stopwords
        self.stemmer            = PorterStemmer()

        # Load English stopwords, but keep question words (they carry intent)
        base_stopwords = set(stopwords.words("english"))
        question_words = {"what", "when", "where", "who", "why", "how", "which"}
        self.stop_words: Set[str] = base_stopwords - question_words

        logger.debug("TextPreprocessor initialized")

    def clean_text(self, text: str) -> str:
        """
        Apply basic text cleaning:
          - Lowercase
          - Remove URLs and emails
          - Remove punctuation
          - Collapse extra whitespace

        Args:
            text (str): Raw input text.

        Returns:
            str: Cleaned text.
        """
        text = text.lower().strip()
        text = re.sub(r"http\S+|www\S+", "", text)         # Remove URLs
        text = re.sub(r"\S+@\S+", "", text)                 # Remove emails
        text = re.sub(r"[^a-zA-Z0-9\s]", " ", text)        # Remove punctuation
        text = re.sub(r"\s+", " ", text).strip()            # Collapse spaces
        return text

    def tokenize(self, text: str) -> List[str]:
        """
        Full preprocessing pipeline: clean → tokenize → filter → stem.

        Args:
            text (str): Raw user input.

        Returns:
            List[str]: Processed tokens.
        """
        # Step 1: Clean
        text = self.clean_text(text)

        # Step 2: Tokenize
        try:
            tokens = word_tokenize(text)
        except Exception:
            tokens = text.split()           # Fallback if NLTK fails

        # Step 3: Remove stopwords
        if self.remove_stopwords:
            tokens = [t for t in tokens if t not in self.stop_words]

        # Step 4: Remove very short tokens (1 char)
        tokens = [t for t in tokens if len(t) > 1]

        # Step 5: Stem
        if self.use_stemming:
            tokens = [self.stemmer.stem(t) for t in tokens]

        return tokens

    def build_vocabulary(self, all_patterns: List[str]) -> List[str]:
        """
        Build a sorted vocabulary list from all training patterns.

        Args:
            all_patterns (List[str]): All pattern strings from intents.

        Returns:
            List[str]: Sorted list of unique stemmed tokens.
        """
        vocab: Set[str] = set()
        for pattern in all_patterns:
            tokens = self.tokenize(pattern)
            vocab.update(tokens)

        vocabulary = sorted(vocab)
        logger.info(f"Vocabulary built: {len(vocabulary)} unique tokens")
        return vocabulary

    def text_to_bow(self, text: str, vocabulary: List[str]) -> List[int]:
        """
        Convert input text to a Bag-of-Words (BoW) vector.

        The BoW vector is a binary array where position i = 1 if the
        vocabulary word at index i appears in the input text.

        Args:
            text (str):             Raw input text.
            vocabulary (List[str]): The vocabulary list.

        Returns:
            List[int]: Binary BoW vector of length len(vocabulary).
        """
        tokens = set(self.tokenize(text))
        bow    = [1 if word in tokens else 0 for word in vocabulary]
        return bow

    def get_token_overlap(self, text: str, pattern: str) -> float:
        """
        Calculate the ratio of overlapping tokens between input and a pattern.
        Used for similarity scoring in intent classification.

        Args:
            text (str):    User input.
            pattern (str): A training pattern.

        Returns:
            float: Overlap ratio in [0.0, 1.0].
        """
        input_tokens   = set(self.tokenize(text))
        pattern_tokens = set(self.tokenize(pattern))

        if not pattern_tokens:
            return 0.0

        overlap = input_tokens.intersection(pattern_tokens)
        # Jaccard similarity: intersection / union
        union   = input_tokens.union(pattern_tokens)
        return len(overlap) / len(union) if union else 0.0
