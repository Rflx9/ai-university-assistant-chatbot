"""
utils/helpers.py — Utility & Helper Functions
===============================================
Author : Anas Dhafer Alzahrani
GitHub : https://github.com/Rflx9
Email  : anaas123190@gmail.com
-----------------------------------------------
Shared utilities used across the project:
  - Confidence level labeling
  - Color coding for UI
  - Timestamp formatting
  - Text truncation
  - JSON I/O helpers
"""

import json
import os
from datetime import datetime
from typing import Dict, Tuple


def get_confidence_label(confidence: float) -> Tuple[str, str]:
    """
    Convert a numeric confidence score to a human-readable label and color.

    Args:
        confidence (float): Score in [0.0, 1.0].

    Returns:
        Tuple of (label, color_hex):
          - label: "Very High", "High", "Medium", "Low", "Very Low"
          - color: Hex color string for UI rendering
    """
    if confidence >= 0.80:
        return "Very High", "#00C851"    # Green
    elif confidence >= 0.60:
        return "High",      "#33b5e5"    # Blue
    elif confidence >= 0.40:
        return "Medium",    "#ffbb33"    # Amber
    elif confidence >= 0.20:
        return "Low",       "#ff8800"    # Orange
    else:
        return "Very Low",  "#ff4444"    # Red


def get_confidence_emoji(confidence: float) -> str:
    """Return an emoji representing the confidence level."""
    if confidence >= 0.80:
        return "🟢"
    elif confidence >= 0.60:
        return "🔵"
    elif confidence >= 0.40:
        return "🟡"
    elif confidence >= 0.20:
        return "🟠"
    else:
        return "🔴"


def format_timestamp(dt: datetime = None) -> str:
    """
    Return a formatted timestamp string.

    Args:
        dt (datetime): Datetime to format. Defaults to now.

    Returns:
        str: Formatted string like "14:35"
    """
    dt = dt or datetime.now()
    return dt.strftime("%H:%M")


def truncate_text(text: str, max_length: int = 100) -> str:
    """
    Truncate text to a maximum length, adding ellipsis if needed.

    Args:
        text (str):       Input text.
        max_length (int): Maximum character count.

    Returns:
        str: Possibly truncated text.
    """
    if len(text) <= max_length:
        return text
    return text[:max_length - 3] + "..."


def intent_tag_to_display(tag: str) -> str:
    """
    Convert an intent tag (snake_case) to a display-friendly name.

    Args:
        tag (str): Intent tag like 'graduation_requirements'.

    Returns:
        str: Display name like 'Graduation Requirements'.
    """
    return tag.replace("_", " ").title()


def load_json(path: str) -> Dict:
    """
    Load and return a JSON file.

    Args:
        path (str): Path to JSON file.

    Returns:
        dict: Parsed JSON content.

    Raises:
        FileNotFoundError: If file doesn't exist.
        json.JSONDecodeError: If file contains invalid JSON.
    """
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def save_json(data: Dict, path: str, indent: int = 2):
    """
    Save a dictionary to a JSON file.

    Args:
        data (dict):  Data to serialize.
        path (str):   Output file path.
        indent (int): JSON indentation level.
    """
    os.makedirs(os.path.dirname(path) if os.path.dirname(path) else ".", exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=indent, ensure_ascii=False)


def get_intent_icon(tag: str) -> str:
    """
    Return an appropriate emoji icon for each intent tag.

    Args:
        tag (str): Intent tag.

    Returns:
        str: Emoji string.
    """
    icons = {
        "greeting":               "👋",
        "farewell":               "👋",
        "thanks":                 "🙏",
        "registration":           "📋",
        "graduation_requirements":"🎓",
        "academic_calendar":      "📅",
        "gpa":                    "📊",
        "financial_aid":          "💰",
        "library":                "📚",
        "student_services":       "🎓",
        "it_support":             "💻",
        "course_info":            "📖",
        "academic_policies":      "📜",
        "housing":                "🏠",
        "clubs_activities":       "🎉",
        "internship":             "💼",
        "default":                "🤔",
    }
    return icons.get(tag, "💬")
