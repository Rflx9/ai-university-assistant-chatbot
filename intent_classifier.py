"""
core/intent_classifier.py — Intent Classification Engine
=========================================================
Author : Anas Dhafer Alzahrani
GitHub : https://github.com/Rflx9
Email  : anaas123190@gmail.com
---------------------------------------------------------
Classifies user input into one of the predefined intents
using a TF-IDF weighted similarity approach with BoW fallback.

Classification Strategy:
  1. Compute token overlap (Jaccard similarity) between input and every pattern
  2. Weight scores using TF-IDF to penalize overly common tokens
  3. Return the best-matching intent with a confidence score
  4. Fall back to 'default' intent if confidence < threshold
"""

import json
import random
import logging
import math
from typing import Dict, List, Tuple, Optional
from collections import Counter

from core.preprocessor import TextPreprocessor

logger = logging.getLogger(__name__)


class IntentClassifier:
    """
    Rule-based + TF-IDF intent classifier for the University Chatbot.

    Attributes:
        intents (List[dict]):      Loaded intent definitions from JSON.
        vocabulary (List[str]):    Stemmed vocabulary from all patterns.
        confidence_threshold (float): Minimum score to accept a classification.

    Example:
        >>> clf = IntentClassifier("data/intents.json")
        >>> result = clf.classify("how do I register for courses?")
        >>> print(result)
        {'intent': 'registration', 'confidence': 0.82, 'response': '...'}
    """

    def __init__(self, intents_path: str, confidence_threshold: float = 0.35):
        """
        Load intents and build internal structures.

        Args:
            intents_path (str):           Path to intents.json.
            confidence_threshold (float): Min confidence to accept intent.
        """
        self.confidence_threshold = confidence_threshold
        self.preprocessor         = TextPreprocessor(
            use_stemming=True,
            remove_stopwords=True
        )

        # Load intents from JSON
        self.intents = self._load_intents(intents_path)

        # Build vocabulary and pattern index
        self.vocabulary     = self._build_vocabulary()
        self.pattern_index  = self._build_pattern_index()
        self.idf_weights    = self._compute_idf()

        logger.info(
            f"IntentClassifier ready — "
            f"{len(self.intents)} intents, "
            f"{len(self.vocabulary)} vocab tokens"
        )

    # ──────────────────────────────────────────────────────────────────────
    # Setup Methods
    # ──────────────────────────────────────────────────────────────────────

    def _load_intents(self, path: str) -> List[dict]:
        """Load and validate the intents JSON file."""
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            intents = data.get("intents", [])
            logger.info(f"Loaded {len(intents)} intents from {path}")
            return intents
        except FileNotFoundError:
            logger.error(f"Intents file not found: {path}")
            raise
        except json.JSONDecodeError as e:
            logger.error(f"Invalid JSON in intents file: {e}")
            raise

    def _build_vocabulary(self) -> List[str]:
        """Build vocabulary from all training patterns."""
        all_patterns = []
        for intent in self.intents:
            all_patterns.extend(intent.get("patterns", []))
        return self.preprocessor.build_vocabulary(all_patterns)

    def _build_pattern_index(self) -> List[Dict]:
        """
        Pre-tokenize all patterns for efficient similarity computation.

        Returns:
            List of dicts: {tag, tokens, original_pattern}
        """
        index = []
        for intent in self.intents:
            tag = intent["tag"]
            for pattern in intent.get("patterns", []):
                tokens = set(self.preprocessor.tokenize(pattern))
                index.append({
                    "tag":      tag,
                    "tokens":   tokens,
                    "pattern":  pattern
                })
        logger.debug(f"Pattern index built: {len(index)} entries")
        return index

    def _compute_idf(self) -> Dict[str, float]:
        """
        Compute Inverse Document Frequency for each vocabulary token.

        IDF penalizes tokens that appear in many patterns (less discriminative).
        IDF(t) = log(N / df(t))  where df(t) = number of patterns containing t.

        Returns:
            Dict mapping token → IDF weight.
        """
        n_patterns = len(self.pattern_index)
        if n_patterns == 0:
            return {}

        # Count how many patterns each token appears in
        doc_freq: Counter = Counter()
        for entry in self.pattern_index:
            for token in entry["tokens"]:
                doc_freq[token] += 1

        # Compute IDF with smoothing (+1 to avoid division by zero)
        idf = {
            token: math.log((n_patterns + 1) / (freq + 1)) + 1.0
            for token, freq in doc_freq.items()
        }
        return idf

    # ──────────────────────────────────────────────────────────────────────
    # Classification
    # ──────────────────────────────────────────────────────────────────────

    def classify(self, user_input: str) -> Dict:
        """
        Classify user input and return the best-matching intent.

        Args:
            user_input (str): Raw text from the user.

        Returns:
            dict with keys:
              - intent (str):      Matched intent tag
              - confidence (float): Score in [0.0, 1.0]
              - response (str):    Selected response text
              - all_scores (dict): Scores for all intents (for analysis)
        """
        if not user_input or not user_input.strip():
            return self._default_response(user_input or "")

        # Tokenize input
        input_tokens = set(self.preprocessor.tokenize(user_input))

        if not input_tokens:
            return self._default_response(user_input)

        # Score each intent
        intent_scores: Dict[str, float] = {}

        for entry in self.pattern_index:
            tag             = entry["tag"]
            pattern_tokens  = entry["tokens"]

            if not pattern_tokens:
                continue

            score = self._compute_similarity(input_tokens, pattern_tokens)

            # Keep the best score per intent tag
            if tag not in intent_scores or score > intent_scores[tag]:
                intent_scores[tag] = score

        if not intent_scores:
            return self._default_response(user_input)

        # Find best intent
        best_intent     = max(intent_scores, key=intent_scores.get)
        best_confidence = intent_scores[best_intent]

        # Normalize confidence to [0, 1]
        best_confidence = min(best_confidence, 1.0)

        logger.debug(
            f"Input: '{user_input}' → Intent: '{best_intent}' "
            f"(confidence: {best_confidence:.3f})"
        )

        # Fall back to default if confidence too low
        if best_confidence < self.confidence_threshold:
            logger.debug(
                f"Confidence {best_confidence:.3f} below threshold "
                f"{self.confidence_threshold} — using default"
            )
            return self._default_response(user_input, intent_scores)

        response = self._get_response(best_intent)

        return {
            "intent":     best_intent,
            "confidence": round(best_confidence, 4),
            "response":   response,
            "all_scores": {k: round(v, 4) for k, v in
                          sorted(intent_scores.items(),
                                 key=lambda x: x[1], reverse=True)[:5]}
        }

    def _compute_similarity(
        self,
        input_tokens: set,
        pattern_tokens: set
    ) -> float:
        """
        Compute TF-IDF weighted Jaccard similarity between two token sets.

        Args:
            input_tokens:   Preprocessed tokens from user input.
            pattern_tokens: Preprocessed tokens from a training pattern.

        Returns:
            float: Weighted similarity score.
        """
        intersection = input_tokens & pattern_tokens
        union        = input_tokens | pattern_tokens

        if not union:
            return 0.0

        # Weight overlap tokens by IDF (rare tokens matter more)
        weighted_intersection = sum(
            self.idf_weights.get(t, 1.0) for t in intersection
        )
        weighted_union = sum(
            self.idf_weights.get(t, 1.0) for t in union
        )

        return weighted_intersection / weighted_union if weighted_union else 0.0

    def _get_response(self, intent_tag: str) -> str:
        """
        Randomly select one of the responses for the matched intent.

        Args:
            intent_tag (str): The matched intent tag.

        Returns:
            str: A response string.
        """
        for intent in self.intents:
            if intent["tag"] == intent_tag:
                responses = intent.get("responses", [])
                if responses:
                    return random.choice(responses)
        return "I'm not sure how to respond to that."

    def _default_response(
        self,
        user_input: str,
        all_scores: Optional[Dict] = None
    ) -> Dict:
        """Return the default fallback response."""
        return {
            "intent":     "default",
            "confidence": 0.0,
            "response":   self._get_response("default"),
            "all_scores": all_scores or {}
        }

    # ──────────────────────────────────────────────────────────────────────
    # Utility Methods
    # ──────────────────────────────────────────────────────────────────────

    def get_all_intents(self) -> List[str]:
        """Return a list of all available intent tags."""
        return [i["tag"] for i in self.intents]

    def get_intent_examples(self, tag: str, n: int = 3) -> List[str]:
        """
        Return sample patterns for a given intent tag.

        Args:
            tag (str): Intent tag.
            n (int):   Max number of examples to return.

        Returns:
            List[str]: Sample patterns.
        """
        for intent in self.intents:
            if intent["tag"] == tag:
                patterns = intent.get("patterns", [])
                return random.sample(patterns, min(n, len(patterns)))
        return []
