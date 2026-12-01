"""
Branch Outcome Patterns Module.

Defines realistic and benchmark branch outcome sequences (30-50 outcomes each)
to evaluate predictor performance across varied control-flow behaviors:
1. tight_loop: Multiple function calls containing a 5-iteration loop (T, T, T, T, T, NT).
2. nested_loop: Outer loop wrapping an inner loop, testing composite branch dynamics.
3. alternating: Pathological strictly alternating sequence (T, NT, T, NT, ...).
4. random_realistic: Workload with high Taken bias (~85%) and sporadic unpredictable anomalies.
"""

# ==============================================================================
# PATTERN 1: Tight Loop across Multiple Function Calls
# ==============================================================================
# Real-World Scenario:
# A utility function containing a small 5-iteration loop is called repeatedly
# by the main program (e.g., processing chunks of data).
#
#   void process_chunk(int *data) {
#       // Loop condition branch at the end of the loop:
#       // Iterations 0, 1, 2, 3, 4 -> Taken (T, T, T, T, T) jumps back to top
#       // On i == 5 (exit)         -> Not Taken (NT) falls through
#       for (int i = 0; i < 5; i++) {
#           data[i] *= 2;
#       }
#   }
#
#   // Caller invokes the function 7 consecutive times:
#   for (int call = 0; call < 7; call++) {
#       process_chunk(buffers[call]);  // Same branch instruction address executed 7x!
#   }
#
# Trace: [T, T, T, T, T, NT] repeated 7 times = 42 outcomes.
# Demo Point:
#   Watch cycle 6 (exit NT) and cycle 7 (re-entry T).
#   The 1-bit predictor mispredicts at exit AND on the next function call's entry
#   (double misprediction penalty).
#   The 2-bit counter's hysteresis stays at Weakly Taken (state 2) and correctly
#   predicts Taken on the next call's first iteration!
tight_loop: list[str] = ["T", "T", "T", "T", "T", "NT"] * 7


# ==============================================================================
# PATTERN 2: Nested Loop (Outer Loop wrapping an Inner Loop)
# ==============================================================================
# Real-World Scenario:
# 2D grid processing, matrix transformation, or nested collection traversal.
#
#   for (int row = 0; row < 4; row++) {          // Outer loop branch: T, T, T, NT
#       for (int col = 0; col < 3; col++) {      // Inner loop branch: T, T, NT
#           matrix[row][col] += offset;
#       }
#   }
#
# Trace:
#   4 outer iterations * (3 inner outcomes * 3 runs + outer branch) = 40 outcomes.
# Demo Point:
#   Multiple loop boundaries occur in quick succession. The 1-bit predictor
#   frequently thrashes between Taken and Not Taken, dropping to 40% accuracy,
#   while the 2-bit counter retains 60% accuracy (+20% advantage).
nested_loop: list[str] = (
    # Outer iteration 1:
    ["T", "T", "NT", "T", "T", "NT", "T", "T", "NT", "T"] +
    # Outer iteration 2:
    ["T", "T", "NT", "T", "T", "NT", "T", "T", "NT", "T"] +
    # Outer iteration 3:
    ["T", "T", "NT", "T", "T", "NT", "T", "T", "NT", "T"] +
    # Outer iteration 4 (final outer exit):
    ["T", "T", "NT", "T", "T", "NT", "T", "T", "NT", "NT"]
)


# ==============================================================================
# PATTERN 3: Alternating Pattern (Strict T, NT, T, NT...)
# ==============================================================================
# Real-World Scenario:
# Parity check, alternating zebra-stripe UI table rows, or ping-pong buffer swaps.
#
#   for (int i = 0; i < 40; i++) {
#       if (i % 2 == 0) {  // Strictly alternating branch: T, NT, T, NT, T, NT...
#           render_even_row();
#       } else {
#           render_odd_row();
#       }
#   }
#
# Trace: 40 outcomes of [T, NT, T, NT...].
# Demo Point:
#   Catastrophic failure mode for 1-bit prediction: drops to 0.0% accuracy!
#   Because 1-bit always predicts the last outcome, it is guaranteed to guess
#   the exact opposite of what happens next. The 2-bit counter hits 50.0%.
alternating: list[str] = ["T", "NT"] * 20


# ==============================================================================
# PATTERN 4: Realistic Workload (~85% Taken with Sporadic Noise)
# ==============================================================================
# Real-World Scenario:
# Production business logic with defensive programming and guard clauses.
# The common "happy path" dominates, with rare error or edge-case interruptions.
#
#   void handle_transaction(Transaction *tx) {
#       if (tx == NULL) return;           // Rarely taken error check (NT)
#       if (tx->is_fraudulent) return;    // Rarely taken anomaly check (NT)
#       process_normal_payment(tx);       // Common execution flow (T)
#   }
#
# Trace: 40 deterministic outcomes (~87.5% Taken with 5 sporadic NT deviations).
# Demo Point:
#   Shows real-world behavior: occasional noise drops 1-bit confidence, while
#   2-bit saturating logic absorbs isolated anomalies and achieves 82.5% vs 72.5%.
random_realistic: list[str] = [
    "T", "T", "T", "T", "NT",  # 5
    "T", "T", "T", "T", "T",   # 10
    "T", "NT", "T", "T", "T",  # 15
    "T", "T", "NT", "T", "T",  # 20
    "T", "T", "T", "T", "T",   # 25
    "NT", "T", "T", "T", "T",  # 30
    "T", "T", "T", "NT", "T",  # 35
    "T", "T", "T", "T", "T",   # 40
]


# Dictionary mapping pattern names to their outcome lists
PATTERNS: dict[str, list[str]] = {
    "tight_loop": tight_loop,
    "nested_loop": nested_loop,
    "alternating": alternating,
    "random_realistic": random_realistic,
}

# Human-readable descriptions of each pattern
PATTERN_DESCRIPTIONS: dict[str, str] = {
    "tight_loop": "Tight Loop across Multiple Function Calls (5 T + 1 Exit NT, 7 calls)",
    "nested_loop": "Nested Loop (4 outer iterations wrapping 3 inner loop runs)",
    "alternating": "Alternating (Strict T, NT, T, NT... pathological thrashing)",
    "random_realistic": "Realistic Workload (~85% Taken with sporadic error checks)",
}
