"""
tests/evaluate.py — Chatbot Evaluation & Accuracy Testing
===========================================================
Author : Anas Dhafer Alzahrani
GitHub : https://github.com/Rflx9
Email  : anaas123190@gmail.com
-----------------------------------------------------------
Runs a suite of test cases against the chatbot and reports:
  - Overall accuracy
  - Per-intent accuracy
  - Confusion cases
  - Confidence distribution

Usage:
    python tests/evaluate.py
"""

import sys
import os
import json
from typing import List, Dict, Tuple
from collections import defaultdict

# Make parent directory importable
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.chatbot import UniversityChatbot


# ──────────────────────────────────────────────────────────────────────────
# Test Suite
# Each entry: (user_input, expected_intent_tag)
# ──────────────────────────────────────────────────────────────────────────
TEST_CASES: List[Tuple[str, str]] = [
    # Greeting
    ("hello",                               "greeting"),
    ("hi there",                            "greeting"),
    ("good morning",                        "greeting"),
    ("hey",                                 "greeting"),

    # Registration
    ("how do I register for courses",       "registration"),
    ("course registration process",         "registration"),
    ("how to enroll in a class",            "registration"),
    ("add or drop a course",                "registration"),
    ("when does registration open",         "registration"),

    # Graduation
    ("what are the graduation requirements","graduation_requirements"),
    ("how many credits do I need to graduate","graduation_requirements"),
    ("how to apply for graduation",         "graduation_requirements"),
    ("minimum GPA to graduate",             "graduation_requirements"),

    # Academic Calendar
    ("when does the semester start",        "academic_calendar"),
    ("academic calendar dates",             "academic_calendar"),
    ("when are final exams",                "academic_calendar"),
    ("spring break dates",                  "academic_calendar"),

    # GPA
    ("how is GPA calculated",              "gpa"),
    ("what is the grading system",         "gpa"),
    ("how to improve my GPA",              "gpa"),
    ("letter grade scale",                 "gpa"),

    # Financial Aid
    ("how to apply for financial aid",     "financial_aid"),
    ("scholarship application",            "financial_aid"),
    ("how much is tuition",                "financial_aid"),
    ("payment plans for tuition",          "financial_aid"),

    # Library
    ("library hours",                      "library"),
    ("how to borrow books",                "library"),
    ("library online resources",           "library"),
    ("book a study room",                  "library"),

    # Student Services
    ("tutoring services",                  "student_services"),
    ("counseling services",                "student_services"),
    ("career center",                      "student_services"),
    ("mental health support",              "student_services"),

    # IT Support
    ("IT support help",                    "it_support"),
    ("forgot my password",                 "it_support"),
    ("university wifi not working",        "it_support"),
    ("free software for students",         "it_support"),

    # Course Info
    ("what CS courses are available",      "course_info"),
    ("course prerequisites",               "course_info"),
    ("machine learning course details",    "course_info"),

    # Academic Policies
    ("attendance policy",                  "academic_policies"),
    ("plagiarism rules",                   "academic_policies"),
    ("how to appeal a grade",             "academic_policies"),
    ("academic probation rules",          "academic_policies"),

    # Housing
    ("student housing options",            "housing"),
    ("dormitory application",              "housing"),
    ("on campus living costs",             "housing"),

    # Clubs
    ("student clubs to join",              "clubs_activities"),
    ("extracurricular activities",         "clubs_activities"),
    ("sports teams on campus",             "clubs_activities"),

    # Internship
    ("how to find an internship",          "internship"),
    ("internship credit hours",            "internship"),
    ("career fair dates",                  "internship"),

    # Farewell
    ("goodbye",                            "farewell"),
    ("thanks bye",                         "farewell"),

    # Thanks
    ("thank you",                          "thanks"),
    ("that was helpful",                   "thanks"),
]


def run_evaluation():
    """Run the full test suite and print results."""

    print("\n" + "=" * 65)
    print("   🧪 UNIVERSITY CHATBOT — EVALUATION SUITE")
    print("=" * 65 + "\n")

    # Initialize chatbot
    bot = UniversityChatbot(
        config_path  = "data/config.json",
        intents_path = "data/intents.json"
    )

    # Track results
    results = []
    correct = 0
    per_intent_correct  = defaultdict(int)
    per_intent_total    = defaultdict(int)
    confidence_sum      = 0.0
    failures            = []

    print(f"Running {len(TEST_CASES)} test cases...\n")
    print(f"{'#':<4} {'Input':<42} {'Expected':<24} {'Got':<24} {'Conf':>6} {'✓/✗'}")
    print("-" * 110)

    for i, (user_input, expected_intent) in enumerate(TEST_CASES, 1):
        result       = bot.respond(user_input)
        predicted    = result["intent"]
        confidence   = result["confidence"]
        is_correct   = (predicted == expected_intent)

        if is_correct:
            correct += 1
            per_intent_correct[expected_intent] += 1
            status = "✅"
        else:
            status = "❌"
            failures.append({
                "input":     user_input,
                "expected":  expected_intent,
                "predicted": predicted,
                "confidence": confidence
            })

        per_intent_total[expected_intent] += 1
        confidence_sum += confidence

        print(
            f"{i:<4} {user_input[:40]:<42} "
            f"{expected_intent:<24} {predicted:<24} "
            f"{confidence:>6.3f} {status}"
        )

        results.append({
            "input":      user_input,
            "expected":   expected_intent,
            "predicted":  predicted,
            "confidence": confidence,
            "correct":    is_correct
        })

    # ── Summary ──────────────────────────────────────────────────────────
    total           = len(TEST_CASES)
    accuracy        = correct / total * 100
    avg_confidence  = confidence_sum / total

    print("\n" + "=" * 65)
    print("   📊 RESULTS SUMMARY")
    print("=" * 65)
    print(f"  Total Tests       : {total}")
    print(f"  Correct           : {correct}")
    print(f"  Wrong             : {total - correct}")
    print(f"  Accuracy          : {accuracy:.1f}%")
    print(f"  Avg Confidence    : {avg_confidence:.3f}")
    print()

    # ── Per-intent breakdown ─────────────────────────────────────────────
    print("  Per-Intent Accuracy:")
    print(f"  {'Intent':<30} {'Correct':>8} {'Total':>7} {'Acc%':>8}")
    print("  " + "-" * 56)
    for intent in sorted(per_intent_total.keys()):
        c   = per_intent_correct[intent]
        t   = per_intent_total[intent]
        acc = c / t * 100
        bar = "█" * int(acc / 10)
        print(f"  {intent:<30} {c:>8} {t:>7} {acc:>7.0f}%  {bar}")

    # ── Failure analysis ─────────────────────────────────────────────────
    if failures:
        print(f"\n  ⚠️  Failed Cases ({len(failures)}):")
        print(f"  {'Input':<35} {'Expected':<24} {'Got':<24} {'Conf':>6}")
        print("  " + "-" * 93)
        for f in failures:
            print(
                f"  {f['input'][:33]:<35} "
                f"{f['expected']:<24} "
                f"{f['predicted']:<24} "
                f"{f['confidence']:>6.3f}"
            )

    print("\n" + "=" * 65)
    grade = "🏆 Excellent" if accuracy >= 90 else "✅ Good" if accuracy >= 75 else "⚠️  Needs Improvement"
    print(f"  Final Grade: {grade}  ({accuracy:.1f}%)")
    print("=" * 65 + "\n")

    # Save results to JSON
    os.makedirs("plots", exist_ok=True)
    output_path = "plots/evaluation_results.json"
    with open(output_path, "w") as f:
        json.dump({
            "accuracy":       round(accuracy, 2),
            "total_tests":    total,
            "correct":        correct,
            "avg_confidence": round(avg_confidence, 4),
            "failures":       failures,
            "results":        results
        }, f, indent=2)

    print(f"  📁 Results saved → {output_path}\n")
    return accuracy


if __name__ == "__main__":
    run_evaluation()
