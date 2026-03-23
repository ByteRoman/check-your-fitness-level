"""
test_evaluator.py — Unit tests for the evaluation logic.

Run with:
    python -m pytest test_evaluator.py -v
or simply:
    python test_evaluator.py

No external dependencies — uses only Python's built-in unittest.
"""

import unittest

from evaluator import (
    evaluate,
    evaluate_bracket,
    evaluate_exercise,
    get_applicable_brackets,
    overall_medal_for_bracket,
)
from models import (
    AgeBracket,
    BracketStandard,
    ExerciseResult,
    ExerciseThresholds,
    Medal,
    UserInput,
)
from standards_data import build_gto_table


class TestEvaluateExercise(unittest.TestCase):
    """Tests for the lowest-level function: single score vs thresholds."""

    def setUp(self):
        self.t = ExerciseThresholds(gold=15, silver=12, bronze=9)

    def test_gold(self):
        self.assertEqual(evaluate_exercise(15, self.t), Medal.GOLD)

    def test_gold_exceeds(self):
        self.assertEqual(evaluate_exercise(20, self.t), Medal.GOLD)

    def test_silver(self):
        self.assertEqual(evaluate_exercise(12, self.t), Medal.SILVER)

    def test_bronze(self):
        self.assertEqual(evaluate_exercise(9, self.t), Medal.BRONZE)

    def test_none(self):
        self.assertEqual(evaluate_exercise(8, self.t), Medal.NONE)

    def test_zero(self):
        self.assertEqual(evaluate_exercise(0, self.t), Medal.NONE)


class TestOverallMedal(unittest.TestCase):
    """Overall bracket medal = weakest exercise medal."""

    def _make_results(self, medals: list[str]) -> list[ExerciseResult]:
        """Helper: build a list of ExerciseResults with given medals."""
        t = ExerciseThresholds(gold=10, silver=5, bronze=1)
        return [
            ExerciseResult(exercise=f"ex{i}", user_score=0, thresholds=t, medal=m)
            for i, m in enumerate(medals)
        ]

    def test_all_gold(self):
        results = self._make_results([Medal.GOLD, Medal.GOLD, Medal.GOLD])
        self.assertEqual(overall_medal_for_bracket(results), Medal.GOLD)

    def test_mixed_gold_silver(self):
        results = self._make_results([Medal.GOLD, Medal.SILVER, Medal.GOLD])
        self.assertEqual(overall_medal_for_bracket(results), Medal.SILVER)

    def test_one_none_drags_down(self):
        results = self._make_results([Medal.GOLD, Medal.GOLD, Medal.NONE])
        self.assertEqual(overall_medal_for_bracket(results), Medal.NONE)

    def test_empty_list(self):
        self.assertEqual(overall_medal_for_bracket([]), Medal.NONE)


class TestGetApplicableBrackets(unittest.TestCase):
    """Bracket selection: same sex, own bracket + younger only."""

    def setUp(self):
        self.table = build_gto_table()

    def test_youngest_male_only_own_bracket(self):
        user = UserInput(age=19, sex="male", results={})
        brackets = get_applicable_brackets(user, self.table)
        # Only the 19-28 bracket qualifies (no younger brackets exist)
        self.assertEqual(len(brackets), 1)
        self.assertEqual(brackets[0].bracket.min_age, 19)

    def test_older_male_includes_younger(self):
        user = UserInput(age=35, sex="male", results={})
        brackets = get_applicable_brackets(user, self.table)
        # Should include 19-28 and 29-39
        min_ages = [b.bracket.min_age for b in brackets]
        self.assertIn(19, min_ages)
        self.assertIn(29, min_ages)
        # Should NOT include 40-49
        self.assertNotIn(40, min_ages)

    def test_sex_filter(self):
        user = UserInput(age=35, sex="female", results={})
        brackets = get_applicable_brackets(user, self.table)
        for b in brackets:
            self.assertEqual(b.sex, "female")

    def test_sorted_youngest_first(self):
        user = UserInput(age=55, sex="male", results={})
        brackets = get_applicable_brackets(user, self.table)
        min_ages = [b.bracket.min_age for b in brackets]
        self.assertEqual(min_ages, sorted(min_ages))

    def test_unknown_age_returns_empty(self):
        user = UserInput(age=10, sex="male", results={})  # no bracket covers age 10
        brackets = get_applicable_brackets(user, self.table)
        self.assertEqual(brackets, [])


class TestFullEvaluation(unittest.TestCase):
    """Integration tests for the top-level evaluate() function."""

    def setUp(self):
        self.table = build_gto_table()

    def test_gold_user_youngest_bracket(self):
        """User who exceeds all gold thresholds in their only bracket."""
        user = UserInput(
            age=22,
            sex="female",
            results={"pullups": 10, "pushups": 20, "situps": 25},
        )
        report = evaluate(user, self.table)
        self.assertEqual(report.best_medal_overall, Medal.GOLD)
        self.assertEqual(len(report.bracket_results), 1)

    def test_no_medal_user(self):
        """User who scores below bronze on every exercise."""
        user = UserInput(
            age=22,
            sex="female",
            results={"pullups": 0, "pushups": 0, "situps": 0},
        )
        report = evaluate(user, self.table)
        self.assertEqual(report.best_medal_overall, Medal.NONE)

    def test_older_user_evaluated_against_younger_brackets(self):
        """A 55-year-old should be evaluated against 3 brackets (19-28, 29-39, 40-49, 50-59)."""
        user = UserInput(
            age=55,
            sex="male",
            results={"pullups": 10, "pushups": 30, "situps": 20},
        )
        report = evaluate(user, self.table)
        # Brackets: 19-28, 29-39, 40-49, 50-59
        self.assertEqual(len(report.bracket_results), 4)

    def test_report_contains_programme_name(self):
        user = UserInput(age=22, sex="male", results={})
        report = evaluate(user, self.table)
        self.assertIn("GTO", report.programme_name)


if __name__ == "__main__":
    unittest.main(verbosity=2)
