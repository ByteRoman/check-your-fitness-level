"""
main.py — Entry point for the GTO fitness standards calculator.

Right now this uses hardcoded mock inputs so you can run the program
immediately and see structured output.  In a future iteration, this file
will be replaced with a proper input module (CLI prompts, web form, etc.)
without touching any other file.

Run:
    python main.py
"""

from evaluator import evaluate
from models import UserInput
from presenter import render_report
from standards_data import build_gto_table


# ---------------------------------------------------------------------------
# Mock inputs — replace these with real user input later
# ---------------------------------------------------------------------------

# Three test cases that exercise different paths through the evaluator:

MOCK_INPUTS = [
    # Case 1: A 35-year-old man — falls in 29–39 bracket, also evaluated vs 19–28
    UserInput(
        age=41,
        sex="male",
        results={
            "pullups": 12,   # gold in 29-39 (≥12), gold in 19-28 (≥15)? no → silver
            "pushups": 30,   # silver in 29-39 (≥30), silver in 19-28 (≥35)? yes
            "situps":  40,   # silver in 29-39 (≥20), silver in 19-28 (≥25)? no → bronze
        },
    ),

    # Case 2: A 22-year-old woman — only her own bracket (youngest), gold attempt
    UserInput(
        age=22,
        sex="female",
        results={
            "pullups": 10,
            "pushups": 21,
            "situps":  26,
        },
    ),

    # Case 3: A 55-year-old man — evaluated against 3 brackets
    UserInput(
        age=55,
        sex="male",
        results={
            "pullups": 8,
            "pushups": 22,
            "situps":  16,
        },
    ),
]


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> None:
    """Load standards, evaluate each mock user, and print results."""

    # Load the standards table once — in a multi-country future,
    # this becomes a dict of tables keyed by programme name.
    table = build_gto_table()

    for i, user_input in enumerate(MOCK_INPUTS, start=1):
        print(f"\n{'#' * 60}")
        print(f"#  TEST CASE {i}")
        print(f"{'#' * 60}")

        # evaluate() is the single call into the logic layer.
        report = evaluate(user_input, table)

        # render_report() is the single call into the presentation layer.
        print(render_report(report))


if __name__ == "__main__":
    main()
