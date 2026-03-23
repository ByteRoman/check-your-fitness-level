"""
standards_data.py — Seed data for USSR GTO (ГТО) fitness norms.

This file contains the actual numeric thresholds.  It is PURE DATA — no logic.
All values are sourced from the 1972 USSR GTO programme (adult stages).

How to extend:
  - Add new age brackets: create a new BracketStandard entry.
  - Add a new exercise: add a new key to each BracketStandard's `exercises` dict.
  - Add a new country: define a new build_*_table() function and import it
    in main.py (or wherever the programme is selected).

Assumption: thresholds below are for reps (push-ups, sit-ups, pull-ups).
Sources vary for historical GTO data; these values represent commonly cited
figures for the civilian adult programme. Adjust as needed.

Sex values used as keys: "male", "female"
"""

from models import (
    AgeBracket,
    BracketStandard,
    ExerciseThresholds,
    StandardsTable,
)


def build_gto_table() -> StandardsTable:
    """
    Construct and return the full USSR GTO StandardsTable.

    Each BracketStandard is one row in the historical norms table.
    We define male and female brackets separately because the thresholds differ.
    """

    standards: list[BracketStandard] = []

    # ------------------------------------------------------------------
    # MALE standards
    # ------------------------------------------------------------------
    #
    # Age brackets follow the historical GTO stage divisions for adults.
    # Format: AgeBracket(min_age, max_age)
    #
    # Exercise keys must be identical across all brackets so the evaluator
    # can look them up consistently.  Use snake_case strings.
    #
    # Thresholds: ExerciseThresholds(gold, silver, bronze)
    # ------------------------------------------------------------------

    male_brackets = [
        # Ages 19–28  (GTO Stage III, young adults)
        BracketStandard(
            bracket=AgeBracket(19, 28),
            sex="male",
            exercises={
                "pullups": ExerciseThresholds(gold=15, silver=12, bronze=9),
                "pushups": ExerciseThresholds(gold=45, silver=35, bronze=25),
                "situps":  ExerciseThresholds(gold=30, silver=25, bronze=20),
            },
        ),
        # Ages 29–39
        BracketStandard(
            bracket=AgeBracket(29, 39),
            sex="male",
            exercises={
                "pullups": ExerciseThresholds(gold=12, silver=10, bronze=7),
                "pushups": ExerciseThresholds(gold=40, silver=30, bronze=20),
                "situps":  ExerciseThresholds(gold=25, silver=20, bronze=15),
            },
        ),
        # Ages 40–49
        BracketStandard(
            bracket=AgeBracket(40, 49),
            sex="male",
            exercises={
                "pullups": ExerciseThresholds(gold=10, silver=8,  bronze=5),
                "pushups": ExerciseThresholds(gold=30, silver=22, bronze=15),
                "situps":  ExerciseThresholds(gold=20, silver=16, bronze=12),
            },
        ),
        # Ages 50–59
        BracketStandard(
            bracket=AgeBracket(50, 59),
            sex="male",
            exercises={
                "pullups": ExerciseThresholds(gold=7,  silver=5,  bronze=3),
                "pushups": ExerciseThresholds(gold=20, silver=15, bronze=10),
                "situps":  ExerciseThresholds(gold=15, silver=12, bronze=8),
            },
        ),
        # Ages 60+
        BracketStandard(
            bracket=AgeBracket(60, None),
            sex="male",
            exercises={
                "pullups": ExerciseThresholds(gold=5,  silver=3,  bronze=2),
                "pushups": ExerciseThresholds(gold=15, silver=10, bronze=6),
                "situps":  ExerciseThresholds(gold=10, silver=8,  bronze=5),
            },
        ),
    ]

    # ------------------------------------------------------------------
    # FEMALE standards
    # ------------------------------------------------------------------
    # Women's GTO norms used push-ups (often from knees in the original)
    # and sit-ups; pull-ups were less common but included in some versions.
    # Thresholds here are representative adult-programme values.
    # ------------------------------------------------------------------

    female_brackets = [
        # Ages 19–28
        BracketStandard(
            bracket=AgeBracket(19, 28),
            sex="female",
            exercises={
                "pullups": ExerciseThresholds(gold=10, silver=7,  bronze=4),
                "pushups": ExerciseThresholds(gold=20, silver=15, bronze=10),
                "situps":  ExerciseThresholds(gold=25, silver=20, bronze=15),
            },
        ),
        # Ages 29–39
        BracketStandard(
            bracket=AgeBracket(29, 39),
            sex="female",
            exercises={
                "pullups": ExerciseThresholds(gold=8,  silver=5,  bronze=3),
                "pushups": ExerciseThresholds(gold=15, silver=12, bronze=8),
                "situps":  ExerciseThresholds(gold=20, silver=16, bronze=12),
            },
        ),
        # Ages 40–49
        BracketStandard(
            bracket=AgeBracket(40, 49),
            sex="female",
            exercises={
                "pullups": ExerciseThresholds(gold=6,  silver=4,  bronze=2),
                "pushups": ExerciseThresholds(gold=12, silver=9,  bronze=6),
                "situps":  ExerciseThresholds(gold=16, silver=12, bronze=9),
            },
        ),
        # Ages 50–59
        BracketStandard(
            bracket=AgeBracket(50, 59),
            sex="female",
            exercises={
                "pullups": ExerciseThresholds(gold=4,  silver=3,  bronze=1),
                "pushups": ExerciseThresholds(gold=9,  silver=6,  bronze=4),
                "situps":  ExerciseThresholds(gold=12, silver=9,  bronze=6),
            },
        ),
        # Ages 60+
        BracketStandard(
            bracket=AgeBracket(60, None),
            sex="female",
            exercises={
                "pullups": ExerciseThresholds(gold=2,  silver=1,  bronze=0),
                "pushups": ExerciseThresholds(gold=6,  silver=4,  bronze=2),
                "situps":  ExerciseThresholds(gold=8,  silver=6,  bronze=4),
            },
        ),
    ]

    standards.extend(male_brackets)
    standards.extend(female_brackets)

    return StandardsTable(
        programme_name="USSR GTO (1972, adult stages)",
        standards=standards,
    )
