"""
Branch Predictors Module.

This module implements two classic dynamic branch prediction schemes:
1. OneBitPredictor: A 1-bit last-outcome predictor.
2. TwoBitPredictor: A 2-bit bimodal saturating counter predictor.

Architecture & Theory:
-----------------------
In pipelined superscalar processors, branch mispredictions cause costly pipeline
flushes, squandering instructions in flight and degrading Instructions Per Cycle (IPC).
Dynamic branch predictors exploit temporal and spatial locality to predict whether
a conditional branch will be Taken ('T') or Not Taken ('NT') before the condition
is evaluated in the execution/branch-resolution pipeline stage.

- 1-Bit Predictor:
  Records the single most recent outcome (0 = NT, 1 = T). While computationally trivial
  and requiring minimal storage, it exhibits high sensitivity to transient outcomes.
  In repetitive loops, the terminal 'Not Taken' exit outcome flips the bit to 0. When the
  loop is subsequently re-entered, the predictor starts in state 0 ('NT') and mispredicts
  the first iteration. This leads to two mispredictions per loop execution (one at exit,
  and one upon re-entry), commonly known as the "double misprediction" penalty.

- 2-Bit Saturating Counter Predictor (Bimodal with Hysteresis):
  Maintains a 4-state Finite State Machine (FSM) represented by a 2-bit counter (0 to 3):
    State 0 (00b): Strongly Not Taken (SNT) -> Predicts NT
    State 1 (01b): Weakly Not Taken   (WNT) -> Predicts NT
    State 2 (10b): Weakly Taken       (WT)  -> Predicts T
    State 3 (11b): Strongly Taken     (ST)  -> Predicts T

  Why Saturation Matters:
  -----------------------
  1. Preventing Arithmetic Overflow / Underflow (Wrap-around):
     Hardware registers have fixed bit widths (2 bits here). Without saturation, incrementing
     state 3 (11b) on consecutive 'Taken' branches would wrap around to 0 (00b), causing an
     erroneous flip from Strongly Taken to Strongly Not Taken! Saturation caps increments at 3
     and decrements at 0, preserving state integrity under extended unidirectional runs.
  2. Bounding Historical Inertia (Phase Adaptability):
     If an unbounded integer were used, a branch taken 10,000 times would accumulate a weight
     of 10,000. When program execution transitions to a new phase where the branch is rarely
     taken, it would require 5,000+ opposite outcomes just to alter the prediction. Saturation
     bounds confidence to at most two steps away from the decision boundary, enabling fast
     adaptation to phase changes while rejecting single-event noise.

  Why Hysteresis Helps with Loops:
  --------------------------------
  Hysteresis refers to the lag between an input change and the corresponding system response,
  providing inertial memory. In a 2-bit predictor, crossing the prediction threshold requires
  TWO consecutive opposite outcomes:
    [Strongly Taken: 3] --(NT)--> [Weakly Taken: 2] --(NT)--> [Weakly Not Taken: 1]
  During steady-state loop iterations, the counter reaches Strongly Taken (state 3).
  When the loop exits, a single 'Not Taken' outcome occurs. The counter decrements to state 2
  (Weakly Taken). Because state 2 is still >= 2, the prediction remains 'Taken'. When the loop
  is re-invoked, the predictor correctly guesses 'Taken' on the very first iteration!
  Thus, hysteresis eliminates the entry misprediction, saving 1 misprediction per loop execution.
"""


class OneBitPredictor:
    """
    1-Bit Dynamic Branch Predictor.

    Maintains a single state bit recording the last observed branch outcome.
    State representation:
      0: Predict Not Taken (NT)
      1: Predict Taken (T)
    """

    def __init__(self, initial_state: int = 0) -> None:
        """
        Initialize the 1-bit predictor.

        :param initial_state: Initial state bit, 0 (NT) or 1 (T). Defaults to 0 (NT).
        """
        if initial_state not in (0, 1):
            raise ValueError("Initial state for 1-bit predictor must be 0 (NT) or 1 (T).")
        self.state: int = initial_state

    def predict(self) -> str:
        """
        Predict whether the upcoming branch will be Taken ('T') or Not Taken ('NT').

        State 1 maps to 'T'; State 0 maps to 'NT'.
        """
        return "T" if self.state == 1 else "NT"

    def update(self, actual_outcome: str) -> None:
        """
        Update the predictor state based on the actual resolved branch outcome.

        The 1-bit predictor has zero hysteresis: it directly overwrites its state
        with the latest outcome (1 for 'T', 0 for 'NT'). Consequently, any transient
        event or loop boundary instantly flips the prediction for subsequent cycles.
        """
        if actual_outcome == "T":
            self.state = 1
        elif actual_outcome == "NT":
            self.state = 0
        else:
            raise ValueError(f"Invalid branch outcome '{actual_outcome}'. Expected 'T' or 'NT'.")

    @property
    def state_desc(self) -> str:
        """Formatted human-readable state description."""
        label = "T" if self.state == 1 else "NT"
        return f"{self.state} ({label})"

    def reset(self, initial_state: int = 0) -> None:
        """Reset the predictor to a specific state."""
        self.state = initial_state


class TwoBitPredictor:
    """
    2-Bit Saturating Counter Branch Predictor (Bimodal Predictor with Hysteresis).

    Maintains a 2-bit counter representing confidence states:
      0: Strongly Not Taken (SNT) -> Predicts 'NT'
      1: Weakly Not Taken   (WNT) -> Predicts 'NT'
      2: Weakly Taken       (WT)  -> Predicts 'T'
      3: Strongly Taken     (ST)  -> Predicts 'T'

    State Transition Rules:
      - Actual 'T':  state = min(3, state + 1)
      - Actual 'NT': state = max(0, state - 1)
    """

    STATE_NAMES = {
        0: "Strongly NT",
        1: "Weakly NT",
        2: "Weakly T",
        3: "Strongly T",
    }

    def __init__(self, initial_state: int = 0) -> None:
        """
        Initialize the 2-bit saturating counter branch predictor.

        :param initial_state: Initial state integer (0 to 3). Defaults to 0 (Strongly NT).
        """
        if initial_state not in (0, 1, 2, 3):
            raise ValueError("Initial state for 2-bit predictor must be an integer in range [0, 3].")
        self.state: int = initial_state

    def predict(self) -> str:
        """
        Predict whether the upcoming branch will be Taken ('T') or Not Taken ('NT').

        Decision Boundary:
        - state >= 2 (States 2, 3): Predict 'T'
        - state < 2  (States 0, 1): Predict 'NT'

        In digital hardware, this corresponds to checking the Most Significant Bit (MSB):
          00b (0) -> MSB = 0 -> NT
          01b (1) -> MSB = 0 -> NT
          10b (2) -> MSB = 1 -> T
          11b (3) -> MSB = 1 -> T
        """
        return "T" if self.state >= 2 else "NT"

    def update(self, actual_outcome: str) -> None:
        """
        Update the saturating counter based on the actual outcome.

        - 'T' increments state with an upper saturation bound at 3 (Strongly Taken).
        - 'NT' decrements state with a lower saturation bound at 0 (Strongly Not Taken).

        Why Saturation Matters:
        In hardware logic, counters are bounded by their bit-width. Unbounded addition
        or subtraction causes binary wrap-around (overflow/underflow), which would flip
        high-confidence predictions to the opposite extreme. Saturation prevents roll-over
        and guarantees stability.

        Why Hysteresis Matters:
        Hysteresis provides inertial resistance to rapid oscillations. If a loop executes
        and exits once, the state drops from Strongly Taken (3) to Weakly Taken (2).
        Because state 2 still predicts 'T', the next invocation of the loop correctly
        predicts 'T' on its first iteration, saving the entry misprediction that plagues
        1-bit predictors.
        """
        if actual_outcome == "T":
            # Saturate at 3 (ceiling)
            if self.state < 3:
                self.state += 1
        elif actual_outcome == "NT":
            # Saturate at 0 (floor)
            if self.state > 0:
                self.state -= 1
        else:
            raise ValueError(f"Invalid branch outcome '{actual_outcome}'. Expected 'T' or 'NT'.")

    @property
    def state_desc(self) -> str:
        """Formatted human-readable state description (e.g., '3 (Strongly T)')."""
        name = self.STATE_NAMES.get(self.state, "Unknown")
        return f"{self.state} ({name})"

    def reset(self, initial_state: int = 0) -> None:
        """Reset the predictor to a specific state."""
        self.state = initial_state
