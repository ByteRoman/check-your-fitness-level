"""
presenter.py — Console presentation layer.

This module knows how to turn an EvaluationReport into human-readable text.
It contains ZERO logic — it only formats and prints.

When you move to web/JS:
  - The Python version of this file becomes a JS module that builds HTML.
  - The EvaluationReport structure is identical; only the rendering changes.

When you add PDF output:
  - Add a new presenter (e.g. pdf_presenter.py) that accepts the same
    EvaluationReport and calls a PDF library.  This file is untouched.
"""

from models import EvaluationReport, ExerciseResult, Medal


# Map medal strings to display symbols.
MEDAL_SYMBOLS = {
    Medal.GOLD:   "🥇 GOLD",
    Medal.SILVER: "🥈 SILVER",
    Medal.BRONZE: "🥉 BRONZE",
    Medal.NONE:   "   —  (no medal)",
}


def render_report(report: EvaluationReport) -> str:
    """
    Convert an EvaluationReport into a multi-line string for console output.

    Returns a string (does NOT print).  The caller decides whether to
    print(), write to a file, or pass to a test assertion.
    """
    lines: list[str] = []

    # ---- Header ----
    lines.append("=" * 60)
    lines.append(f"  {report.programme_name}")
    lines.append("=" * 60)
    u = report.user_input
    lines.append(f"  Age: {u.age}   Sex: {u.sex.capitalize()}")
    lines.append(f"  Scores: {_format_scores(u.results)}")
    lines.append("-" * 60)

    if not report.bracket_results:
        lines.append("  No applicable age brackets found for this profile.")
        lines.append("=" * 60)
        return "\n".join(lines)

    # ---- Per-bracket breakdown ----
    for br in report.bracket_results:
        is_own_bracket = br.bracket.contains(u.age)
        bracket_label = br.bracket.label()
        if is_own_bracket:
            bracket_label += "  ← your age group"

        lines.append(f"\n  Age bracket: {bracket_label}")
        lines.append(f"  Overall:     {MEDAL_SYMBOLS[br.overall_medal]}")
        lines.append("")

        # Per-exercise detail
        lines.append(f"    {'Exercise':<12} {'Your score':>11}  "
                     f"{'Bronze':>7} {'Silver':>7} {'Gold':>7}  {'Result'}")
        lines.append("    " + "-" * 52)

        for er in br.exercise_results:
            lines.append(_format_exercise_row(er))

    # ---- Summary ----
    lines.append("")
    lines.append("=" * 60)
    lines.append(f"  BEST RESULT ACROSS ALL EVALUATED BRACKETS:")
    lines.append(f"  {MEDAL_SYMBOLS[report.best_medal_overall]}")
    lines.append("=" * 60)

    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Private helpers
# ---------------------------------------------------------------------------

def _format_scores(results: dict[str, int]) -> str:
    """Format the user's raw input scores for the header line."""
    parts = [f"{k}: {v}" for k, v in results.items()]
    return ",  ".join(parts)


def _format_exercise_row(er: ExerciseResult) -> str:
    """Format one exercise result as a fixed-width table row."""
    t = er.thresholds
    medal_display = MEDAL_SYMBOLS[er.medal]

    return (
        f"    {er.exercise:<12} {er.user_score:>11}  "
        f"{t.bronze:>7} {t.silver:>7} {t.gold:>7}  {medal_display}"
    )
