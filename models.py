"""
models.py — Core data structures for the GTO fitness standards calculator.

Design note: All data containers are plain dataclasses (no logic, no methods that
compute anything). This makes them trivially translatable to JS objects / TypeScript
interfaces later. The logic lives entirely in evaluator.py.
"""

from dataclasses import dataclass, field
from typing import Optional


# ---------------------------------------------------------------------------
# Medal levels
# ---------------------------------------------------------------------------

class Medal:
    """
    Named constants for medal levels.
    Ordered so that GOLD > SILVER > BRONZE > NONE numerically,
    which lets us compare medals with simple integer comparison if needed.
    """
    GOLD   = "gold"
    SILVER = "silver"
    BRONZE = "bronze"
    NONE   = "none"

    # Rank map: higher number = better result.
    # Used in evaluator.py to find the best medal across age groups.
    RANK = {
        "gold":   3,
        "silver": 2,
        "bronze": 1,
        "none":   0,
    }


# ---------------------------------------------------------------------------
# Standards data model
# ---------------------------------------------------------------------------

@dataclass
class ExerciseThresholds:
    """
    Minimum repetitions (or seconds, cm, etc.) required to earn each medal
    for a single exercise in a single age bracket for one sex.

    Assumption: higher numbers are always better (reps, distance).
    If an exercise is measured the other way (e.g. time-to-complete),
    a future `lower_is_better: bool` flag can be added here with zero
    impact on the rest of the code.
    """
    gold:   int
    silver: int
    bronze: int


@dataclass
class AgeBracket:
    """
    Represents one age range, e.g. 18–24.
    `min_age` is inclusive, `max_age` is inclusive.
    None for max_age means "no upper limit" (e.g. 60+).
    """
    min_age: int
    max_age: Optional[int]  # None = open-ended upper bound

    def contains(self, age: int) -> bool:
        """Return True if `age` falls within this bracket."""
        if age < self.min_age:
            return False
        if self.max_age is not None and age > self.max_age:
            return False
        return True

    def label(self) -> str:
        """Human-readable label, e.g. '18–24' or '60+'."""
        if self.max_age is None:
            return f"{self.min_age}+"
        return f"{self.min_age}–{self.max_age}"


@dataclass
class BracketStandard:
    """
    All exercise thresholds for one (age_bracket × sex) combination.

    `exercises` maps exercise name → ExerciseThresholds.
    Example key names: "pushups", "situps", "pullups".
    Using string keys (not enums) keeps this extensible without touching
    the model when new exercises are added.
    """
    bracket: AgeBracket
    sex:     str                                    # "male" or "female"
    exercises: dict[str, ExerciseThresholds] = field(default_factory=dict)


@dataclass
class StandardsTable:
    """
    A complete set of fitness standards for one programme (e.g. USSR GTO).

    `standards` is a flat list of BracketStandard entries.
    The evaluator queries this list; no indexing magic needed here.

    Expansion note: to add a new country, create another StandardsTable
    and register it in standards_data.py — nothing else changes.
    """
    programme_name: str                             # e.g. "USSR GTO (1972)"
    standards: list[BracketStandard] = field(default_factory=list)


# ---------------------------------------------------------------------------
# User input model
# ---------------------------------------------------------------------------

@dataclass
class UserInput:
    """
    Everything the user provides.

    `results` maps exercise name → repetitions (or other numeric score).
    The keys must match the keys used in StandardsTable.
    """
    age:     int
    sex:     str                    # "male" or "female"
    results: dict[str, int]         # e.g. {"pushups": 35, "situps": 20}


# ---------------------------------------------------------------------------
# Output / result models
# ---------------------------------------------------------------------------

@dataclass
class ExerciseResult:
    """
    The outcome for one exercise in one age bracket evaluation.
    """
    exercise:   str
    user_score: int
    thresholds: ExerciseThresholds
    medal:      str                 # one of Medal constants


@dataclass
class BracketResult:
    """
    Full evaluation outcome for one age bracket.

    `overall_medal` is the weakest medal across all exercises
    (you earn gold only if every exercise meets the gold threshold).
    """
    bracket:        AgeBracket
    exercise_results: list[ExerciseResult] = field(default_factory=list)
    overall_medal:  str = Medal.NONE


@dataclass
class EvaluationReport:
    """
    Top-level output of the evaluator.

    Contains one BracketResult per age bracket that was evaluated
    (the user's own bracket + all younger brackets).

    `best_medal_overall` surfaces the single best result across all
    evaluated brackets — useful for a headline summary.
    """
    user_input:         UserInput
    programme_name:     str
    bracket_results:    list[BracketResult] = field(default_factory=list)
    best_medal_overall: str = Medal.NONE
