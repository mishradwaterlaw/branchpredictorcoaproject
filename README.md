# Branch Predictor Simulator

A Python project comparing **1-Bit Last-Outcome** vs. **2-Bit Saturating Counter** dynamic branch predictors across realistic control-flow patterns.

---

## Project Structure

```
branchpredictor/
├── predictors.py        # 1-Bit & 2-Bit saturating counter classes with inline theory
├── simulator.py         # run_trace() cycle-by-cycle evaluation engine
├── patterns.py          # Benchmark sequences: tight_loop, nested_loop, alternating, random_realistic
├── display.py           # Rich-based terminal trace tables and accuracy summary panels
├── main.py              # CLI entry point (argparse)
├── chart.py             # Matplotlib script generating Word report chart (accuracy_comparison.png)
└── requirements.txt     # Dependencies (rich, matplotlib)
```

---

## Setup

Ensure Python 3 is installed. Then install the dependencies:

```bash
pip install -r requirements.txt
```

---

## Usage

### 1. Run a Single Pattern
Run any named pattern to view its cycle-by-cycle execution trace table and side-by-side accuracy summary:

```bash
python main.py --pattern tight_loop
python main.py --pattern nested_loop
python main.py --pattern alternating
python main.py --pattern random_realistic
```

### 2. Run All Patterns Benchmark
Run all benchmark patterns sequentially, showing individual traces followed by a comprehensive summary table:

```bash
python main.py --pattern all
```

Or suppress individual per-cycle traces and view the final summary directly:

```bash
python main.py --pattern all --no-trace
```

### 3. Generate Chart for Word Report
Run the chart script to generate a 300-DPI grouped bar chart (`accuracy_comparison.png`) formatted for inclusion in reports (readable at a 5-inch width):

```bash
python chart.py
```

---

## Architectural Principles

### 1. 1-Bit Predictor
- **State**: Single bit (`0` = Not Taken, `1` = Taken).
- **Behavior**: Directly overwrites state with the last observed branch outcome.
- **Limitation**: Suffers from the "double misprediction" penalty in loops (mispredicts on exit when `NT` occurs, then mispredicts on re-entry because state is still `0`).

### 2. 2-Bit Saturating Counter Predictor (Hysteresis)
- **States**:
  - `0`: Strongly Not Taken (SNT)
  - `1`: Weakly Not Taken (WNT)
  - `2`: Weakly Taken (WT)
  - `3`: Strongly Taken (ST)
- **Prediction**: Predicts `T` if `state >= 2`, else `NT`.
- **Transitions**: Increments on `T` (saturating at 3), decrements on `NT` (saturating at 0).
- **Why Saturation Matters**:
  - Prevents arithmetic overflow/underflow (e.g. `3 + 1` wrapping to `0`), preserving counter stability.
  - Bounds historical memory to at most two steps from the decision threshold, ensuring rapid adaptability to program phase shifts.
- **Why Hysteresis Helps with Loops**:
  - Requires two consecutive opposite outcomes to cross the decision boundary.
  - When a loop terminates, the single `NT` outcome drops state `3` to state `2`.
  - Since state `2` still predicts `T`, the predictor correctly predicts `T` on the next loop re-entry, eliminating the re-entry misprediction.
