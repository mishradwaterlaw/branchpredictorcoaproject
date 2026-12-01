"""
Branch Predictor Simulator Module.

Executes a branch outcome trace against 1-bit and 2-bit branch predictors,
capturing cycle-by-cycle predictions and computing final accuracy percentages.
"""

from typing import Any
from predictors import OneBitPredictor, TwoBitPredictor


def run_trace(
    outcomes: list[str],
    initial_one_bit: int = 0,
    initial_two_bit: int = 0,
) -> tuple[list[dict[str, Any]], float, float]:
    """
    Run an execution trace of branch outcomes against both 1-bit and 2-bit predictors.

    Cycle Processing Sequence:
    1. Sample both predictors' guesses BEFORE applying updates.
    2. Record cycle metrics: cycle number, actual outcome, pre-update states,
       guesses, and hit/miss statuses.
    3. Update both predictors with the actual outcome.
    4. Compute overall accuracy percentage for each predictor.

    :param outcomes: Sequence of branch outcomes ('T' or 'NT').
    :param initial_one_bit: Starting state for 1-bit predictor (0=NT, 1=T).
    :param initial_two_bit: Starting state for 2-bit predictor (0=SNT, 1=WNT, 2=WT, 3=ST).
    :return: A tuple (records, one_bit_acc, two_bit_acc):
             - records: List of per-cycle dictionaries.
             - one_bit_acc: Accuracy percentage (0.0 - 100.0) of 1-bit predictor.
             - two_bit_acc: Accuracy percentage (0.0 - 100.0) of 2-bit predictor.
    """
    if not outcomes:
        return [], 0.0, 0.0

    one_bit = OneBitPredictor(initial_state=initial_one_bit)
    two_bit = TwoBitPredictor(initial_state=initial_two_bit)

    records: list[dict[str, Any]] = []
    one_bit_hits = 0
    two_bit_hits = 0

    for cycle, actual in enumerate(outcomes, start=1):
        # 1. Capture guesses and pre-update states BEFORE updating
        one_bit_guess = one_bit.predict()
        two_bit_guess = two_bit.predict()

        one_bit_state_before = one_bit.state_desc
        two_bit_state_before = two_bit.state_desc

        # 2. Determine hit / miss
        one_bit_hit = (one_bit_guess == actual)
        two_bit_hit = (two_bit_guess == actual)

        if one_bit_hit:
            one_bit_hits += 1
        if two_bit_hit:
            two_bit_hits += 1

        records.append({
            "cycle": cycle,
            "actual": actual,
            "one_bit_guess": one_bit_guess,
            "one_bit_hit": one_bit_hit,
            "one_bit_state": one_bit_state_before,
            "two_bit_guess": two_bit_guess,
            "two_bit_hit": two_bit_hit,
            "two_bit_state": two_bit_state_before,
        })

        # 3. Update both predictors with actual outcome
        one_bit.update(actual)
        two_bit.update(actual)

    total_cycles = len(outcomes)
    one_bit_acc = (one_bit_hits / total_cycles) * 100.0
    two_bit_acc = (two_bit_hits / total_cycles) * 100.0

    return records, one_bit_acc, two_bit_acc
