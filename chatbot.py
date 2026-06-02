"""
core/chatbot.py — Main Chatbot Engine
=======================================
Author : Anas Dhafer Alzahrani
GitHub : https://github.com/Rflx9
Email  : anaas123190@gmail.com
---------------------------------------
The central Chatbot class that orchestrates:
  - NLP preprocessing
  - Intent classification
  - Response generation
  - Conversation history management
  - Logging
"""

import json
import logging
import logging.handlers
import os
from datetime import datetime
from typing import Dict, List, Optional

from core.intent_classifier import IntentClassifier

logger = logging.getLogger(__name__)


class Message:
    """
    Represents a single message in the conversation.

    Attributes:
        role (str):       'user' or 'assistant'
        content (str):    The message text
        timestamp (str):  ISO format timestamp
        intent (str):     Classified intent (for assistant messages)
        confidence (float): Classification confidence score
    """

    def __init__(
        self,
        role: str,
        content: str,
        intent: str = "",
        confidence: float = 0.0
    ):
        self.role       = role
        self.content    = content
        self.timestamp  = datetime.now().strftime("%H:%M")
        self.intent     = intent
        self.confidence = confidence

    def to_dict(self) -> Dict:
        """Serialize message to dictionary."""
        return {
            "role":       self.role,
            "content":    self.content,
            "timestamp":  self.timestamp,
            "intent":     self.intent,
            "confidence": self.confidence,
        }


class UniversityChatbot:
    """
    University Assistant Chatbot — Main Engine.

    Manages the complete conversation lifecycle:
      - Accepts user messages
      - Classifies intent
      - Generates responses
      - Maintains conversation history
      - Logs all interactions

    Example:
        >>> bot = UniversityChatbot()
        >>> result = bot.respond("How do I register for courses?")
        >>> print(result['response'])
    """

    def __init__(
        self,
        config_path: str = "data/config.json",
        intents_path: str = "data/intents.json"
    ):
        """
        Initialize the chatbot with config and intents.

        Args:
            config_path (str):  Path to config.json.
            intents_path (str): Path to intents.json.
        """
        # Load configuration
        self.config = self._load_config(config_path)

        # Setup logging
        self._setup_logging()

        # Initialize intent classifier
        nlp_config = self.config.get("nlp", {})
        self.classifier = IntentClassifier(
            intents_path=intents_path,
            confidence_threshold=nlp_config.get("confidence_threshold", 0.35)
        )

        # Conversation history
        self.history: List[Message] = []
        self.max_history = nlp_config.get("max_history_length", 50)

        # Session statistics
        self.session_stats = {
            "total_messages":   0,
            "successful_intents": 0,
            "fallback_count":   0,
            "session_start":    datetime.now().isoformat(),
        }

        logger.info("UniversityChatbot initialized and ready")

    # ──────────────────────────────────────────────────────────────────────
    # Core Methods
    # ──────────────────────────────────────────────────────────────────────

    def respond(self, user_input: str) -> Dict:
        """
        Process a user message and generate a response.

        Args:
            user_input (str): Raw text input from the user.

        Returns:
            dict with keys:
              - response (str):    The chatbot's response text
              - intent (str):      Classified intent tag
              - confidence (float): Classification confidence [0.0–1.0]
              - timestamp (str):   Response timestamp
              - all_scores (dict): Top-5 intent scores (for transparency)
        """
        user_input = user_input.strip()

        if not user_input:
            return {
                "response":   "Please type a message!",
                "intent":     "empty",
                "confidence": 0.0,
                "timestamp":  datetime.now().strftime("%H:%M"),
                "all_scores": {}
            }

        # ── Classify intent ──────────────────────────────────────────────
        result = self.classifier.classify(user_input)

        # ── Update history ───────────────────────────────────────────────
        user_msg = Message(role="user", content=user_input)
        bot_msg  = Message(
            role       = "assistant",
            content    = result["response"],
            intent     = result["intent"],
            confidence = result["confidence"]
        )

        self._add_to_history(user_msg)
        self._add_to_history(bot_msg)

        # ── Update session stats ─────────────────────────────────────────
        self.session_stats["total_messages"] += 1
        if result["intent"] != "default":
            self.session_stats["successful_intents"] += 1
        else:
            self.session_stats["fallback_count"] += 1

        # ── Log interaction ──────────────────────────────────────────────
        logger.info(
            f"User: '{user_input}' | "
            f"Intent: '{result['intent']}' | "
            f"Confidence: {result['confidence']:.3f}"
        )

        return {
            "response":   result["response"],
            "intent":     result["intent"],
            "confidence": result["confidence"],
            "timestamp":  bot_msg.timestamp,
            "all_scores": result.get("all_scores", {})
        }

    def get_history(self) -> List[Dict]:
        """
        Return the full conversation history as a list of dicts.

        Returns:
            List[dict]: Each dict has role, content, timestamp, etc.
        """
        return [msg.to_dict() for msg in self.history]

    def clear_history(self):
        """Clear conversation history and reset session stats."""
        self.history = []
        self.session_stats = {
            "total_messages":     0,
            "successful_intents": 0,
            "fallback_count":     0,
            "session_start":      datetime.now().isoformat(),
        }
        logger.info("Conversation history cleared")

    def get_session_stats(self) -> Dict:
        """
        Return session statistics.

        Returns:
            dict: Stats including total messages, success rate, etc.
        """
        total = self.session_stats["total_messages"]
        success_rate = (
            self.session_stats["successful_intents"] / total * 100
            if total > 0 else 0
        )
        return {
            **self.session_stats,
            "success_rate_pct": round(success_rate, 1),
            "history_length":   len(self.history),
        }

    def get_welcome_message(self) -> str:
        """Return the chatbot's welcome/greeting message."""
        return (
            "👋 **Welcome to the University Assistant!**\n\n"
            "I'm here to help you with all your university-related questions.\n\n"
            "**I can assist you with:**\n"
            "- 📋 Course registration & enrollment\n"
            "- 🎓 Graduation requirements\n"
            "- 📅 Academic calendar & schedules\n"
            "- 💰 Financial aid & scholarships\n"
            "- 📚 Library services\n"
            "- 💻 IT support\n"
            "- 🏠 Student housing\n"
            "- 🎉 Clubs & activities\n"
            "- 💼 Internships & career services\n"
            "- 📜 Academic policies\n\n"
            "**Just type your question below to get started!**"
        )

    # ──────────────────────────────────────────────────────────────────────
    # Private Helpers
    # ──────────────────────────────────────────────────────────────────────

    def _add_to_history(self, message: Message):
        """Add a message to history, respecting the max length limit."""
        self.history.append(message)
        # Trim oldest messages if we exceed the limit
        if len(self.history) > self.max_history:
            self.history = self.history[-self.max_history:]

    def _load_config(self, config_path: str) -> Dict:
        """Load and return the configuration JSON."""
        try:
            with open(config_path, "r", encoding="utf-8") as f:
                config = json.load(f)
            return config
        except FileNotFoundError:
            logger.warning(f"Config not found at {config_path}, using defaults")
            return {}
        except json.JSONDecodeError as e:
            logger.error(f"Invalid config JSON: {e}")
            return {}

    def _setup_logging(self):
        """Configure the logging system with file and console handlers."""
        log_config  = self.config.get("logging", {})
        log_enabled = log_config.get("enabled", True)

        if not log_enabled:
            return

        log_level   = getattr(logging, log_config.get("level", "INFO"))
        log_file    = log_config.get("log_file", "logs/chatbot.log")
        max_mb      = log_config.get("max_file_size_mb", 5)
        backup_cnt  = log_config.get("backup_count", 3)

        # Create logs directory if needed
        os.makedirs(os.path.dirname(log_file), exist_ok=True)

        # Root logger setup
        root_logger = logging.getLogger()
        root_logger.setLevel(log_level)

        # Format
        fmt = logging.Formatter(
            "[%(asctime)s] %(levelname)-8s %(name)s — %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S"
        )

        # ── Console handler ──────────────────────────────────────────────
        if not root_logger.handlers:
            console_handler = logging.StreamHandler()
            console_handler.setLevel(log_level)
            console_handler.setFormatter(fmt)
            root_logger.addHandler(console_handler)

        # ── Rotating file handler ────────────────────────────────────────
        file_handler = logging.handlers.RotatingFileHandler(
            log_file,
            maxBytes  = max_mb * 1024 * 1024,
            backupCount = backup_cnt,
            encoding  = "utf-8"
        )
        file_handler.setLevel(log_level)
        file_handler.setFormatter(fmt)
        root_logger.addHandler(file_handler)
