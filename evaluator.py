"""
evaluator.py — Pure evaluation logic for GTO fitness standards.

This module contains only functions — no I/O, no printing, no global state.
Every function takes explicit arguments and returns a value.

This design makes the module:
  1. Easily testable (call a function, check its return value).
  2. Trivially translatable to JavaScript (each def → function).
  3. Safe to use in any context (CLI, web server, PDF generator).
"""

from models import (
    AgeBracket,
    BracketResult,
    BracketStandard,
    EvaluationReport,
    ExerciseResult,
    ExerciseThresholds,
    Medal,
    StandardsTable,
    UserInput,
)


# ---------------------------------------------------------------------------
# Step 1 — Medal for a single exercise score
# ---------------------------------------------------------------------------

def evaluate_exercise(score: int, thresholds: ExerciseThresholds) -> str:
    """
    Compare one numeric score against gold/silver/bronze thresholds.

    Returns the best medal the score qualifies for, or Medal.NONE.

    Args:
        score:      The user's result (reps, seconds, cm, etc.).
        thresholds: The min values required for each medal.

    Returns:
        One of: Medal.GOLD, Medal.SILVER, Medal.BRONZE, Medal.NONE

    Examples:
        >>> evaluate_exercise(15, ExerciseThresholds(gold=15, silver=12, bronze=9))
        'gold'
        >>> evaluate_exercise(10, ExerciseThresholds(gold=15, silver=12, bronze=9))
        'silver'
        >>> evaluate_exercise(5,  ExerciseThresholds(gold=15, silver=12, bronze=9))
        'none'
    """
    if score >= thresholds.gold:
        return Medal.GOLD
    if score >= thresholds.silver:
        return Medal.SILVER
    if score >= thresholds.bronze:
        return Medal.BRONZE
    return Medal.NONE


# ---------------------------------------------------------------------------
# Step 2 — Overall medal for one bracket (weakest exercise wins)
# ---------------------------------------------------------------------------

def overall_medal_for_bracket(exercise_results: list[ExerciseResult]) -> str:
    """
    Determine the overall medal for a bracket given per-exercise results.

    Rule: you earn the medal level at which ALL exercises qualify.
    The overall medal is therefore the *minimum* (weakest) medal across
    all exercises.

    If any exercise earns Medal.NONE, the overall result is Medal.NONE.

    Args:
        exercise_results: List of ExerciseResult objects for one bracket.

    Returns:
        The weakest medal string across all exercises.
    """
    if not exercise_results:
        return Medal.NONE

    # Find the minimum rank across all exercise medals.
    min_rank = min(Medal.RANK[er.medal] for er in exercise_results)

    # Reverse-look up the medal name from the rank.
    rank_to_medal = {v: k for k, v in Medal.RANK.items()}
    return rank_to_medal[min_rank]


# ---------------------------------------------------------------------------
# Step 3 — Evaluate user against one bracket
# ---------------------------------------------------------------------------

def evaluate_bracket(
    user_input: UserInput,
    bracket_standard: BracketStandard,
) -> BracketResult:
    """
    Evaluate a user's results against a single age-bracket's standards.

    Only exercises present in BOTH user_input.results AND
    bracket_standard.exercises are evaluated.  Missing exercises on the
    user side are silently skipped (they simply won't contribute a medal).
    This is intentional: if a user hasn't done an exercise, we don't
    penalise the bracket result — the caller (evaluate_all_brackets) can
    enforce completeness if desired.

    Args:
        user_input:        The user's age, sex, and exercise scores.
        bracket_standard:  One row from the StandardsTable.

    Returns:
        A BracketResult with per-exercise breakdowns and an overall medal.
    """
    exercise_results: list[ExerciseResult] = []

    for exercise_name, thresholds in bracket_standard.exercises.items():
        user_score = user_input.results.get(exercise_name, 0)
        medal = evaluate_exercise(user_score, thresholds)

        exercise_results.append(
            ExerciseResult(
                exercise=exercise_name,
                user_score=user_score,
                thresholds=thresholds,
                medal=medal,
            )
        )

    overall = overall_medal_for_bracket(exercise_results)

    return BracketResult(
        bracket=bracket_standard.bracket,
        exercise_results=exercise_results,
        overall_medal=overall,
    )


# ---------------------------------------------------------------------------
# Step 4 — Select which brackets to evaluate
# ---------------------------------------------------------------------------

def get_applicable_brackets(
    user_input: UserInput,
    table: StandardsTable,
) -> list[BracketStandard]:
    """
    Return all brackets from the table that apply to the user.

    Rules (per spec):
      - Same sex as the user only.
      - The user's own age bracket.
      - All brackets YOUNGER than the user's bracket (i.e. lower min_age).
      - Older brackets are excluded entirely.

    "Younger bracket" means: a bracket whose min_age is strictly less than
    the min_age of the user's own bracket.

    Args:
        user_input: The user's age and sex.
        table:      The full StandardsTable.

    Returns:
        Filtered, sorted list of BracketStandard (youngest first).
    """
    # Filter by sex first.
    same_sex = [s for s in table.standards if s.sex == user_input.sex]

    # Find the bracket the user actually belongs to.
    user_bracket = _find_user_bracket(user_input.age, same_sex)

    if user_bracket is None:
        # No bracket matches this age — return empty list.
        # The caller will produce an empty report.
        return []

    user_min_age = user_bracket.bracket.min_age

    # Keep: user's own bracket + all brackets with a lower min_age.
    applicable = [
        s for s in same_sex
        if s.bracket.min_age <= user_min_age
    ]

    # Sort youngest-first for consistent output order.
    applicable.sort(key=lambda s: s.bracket.min_age)

    return applicable


def _find_user_bracket(
    age: int,
    bracket_standards: list[BracketStandard],
) -> BracketStandard | None:
    """
    Return the BracketStandard whose age range contains `age`, or None.

    This is a private helper (leading underscore = internal use only).
    In JavaScript, this becomes a module-private function.
    """
    for bs in bracket_standards:
        if bs.bracket.contains(age):
            return bs
    return None


# ---------------------------------------------------------------------------
# Step 5 — Top-level evaluator
# ---------------------------------------------------------------------------

def evaluate(user_input: UserInput, table: StandardsTable) -> EvaluationReport:
    """
    Run a full evaluation of one user against a StandardsTable.

    This is the single public entry point for the evaluation logic.
    It orchestrates steps 1–4 and assembles an EvaluationReport.

    Args:
        user_input:  The user's age, sex, and exercise scores.
        table:       A StandardsTable (e.g. from build_gto_table()).

    Returns:
        An EvaluationReport with results for every applicable bracket.
    """
    applicable = get_applicable_brackets(user_input, table)

    bracket_results: list[BracketResult] = []
    for bracket_standard in applicable:
        result = evaluate_bracket(user_input, bracket_standard)
        bracket_results.append(result)

    # Determine the single best medal across all brackets.
    best = Medal.NONE
    for br in bracket_results:
        if Medal.RANK[br.overall_medal] > Medal.RANK[best]:
            best = br.overall_medal

    return EvaluationReport(
        user_input=user_input,
        programme_name=table.programme_name,
        bracket_results=bracket_results,
        best_medal_overall=best,
    )
