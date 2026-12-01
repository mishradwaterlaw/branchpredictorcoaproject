"""
Main CLI Entry Point for Branch Predictor Simulator.

Provides command-line arguments to simulate branch outcome patterns
and inspect predictor traces and accuracy comparisons.
"""

import argparse
import sys
from patterns import PATTERNS, PATTERN_DESCRIPTIONS
from simulator import run_trace
from display import render_trace_table, render_summary_panel, render_all_patterns_table, console


def parse_arguments() -> argparse.Namespace:
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description="Branch Predictor Simulator: Compare 1-bit vs 2-bit Saturating Counter Predictors.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py --pattern tight_loop
  python main.py --pattern nested_loop
  python main.py --pattern alternating
  python main.py --pattern random_realistic
  python main.py --pattern all
        """,
    )

    pattern_choices = list(PATTERNS.keys()) + ["all"]
    parser.add_argument(
        "--pattern",
        type=str,
        default="all",
        choices=pattern_choices,
        help="Branch outcome sequence pattern to evaluate (default: all).",
    )
    parser.add_argument(
        "--no-trace",
        action="store_true",
        help="Suppress cycle-by-cycle trace table when running multiple patterns.",
    )

    return parser.parse_args()


def run_single_pattern(pattern_name: str, show_trace: bool = True) -> dict[str, any]:
    """Execute simulation for a single branch pattern."""
    outcomes = PATTERNS[pattern_name]
    desc = PATTERN_DESCRIPTIONS.get(pattern_name, pattern_name)

    records, one_bit_acc, two_bit_acc = run_trace(outcomes)

    if show_trace:
        console.print(f"\n[bold yellow]>>> Running Simulation for Pattern:[/] [bold cyan]{pattern_name}[/] ({desc})")
        render_trace_table(records, pattern_name=pattern_name)
    
    render_summary_panel(one_bit_acc, two_bit_acc, pattern_name=f"{pattern_name} ({desc})")

    return {
        "name": pattern_name,
        "description": desc,
        "cycles": len(outcomes),
        "one_bit_acc": one_bit_acc,
        "two_bit_acc": two_bit_acc,
    }


def main() -> None:
    """Entry point for CLI execution."""
    args = parse_arguments()

    if args.pattern == "all":
        console.print("[bold bright_white on dark_blue] Running Complete Branch Predictor Benchmark Suite [/]\n")
        all_results = []
        
        for pattern_name in PATTERNS:
            # Show individual trace and summary panel for each pattern
            res = run_single_pattern(pattern_name, show_trace=not args.no_trace)
            all_results.append(res)
            console.print("")

        # Render grand summary table comparing all patterns
        render_all_patterns_table(all_results)
        console.print(
            "\n[dim tip]Tip: Run [bold green]python chart.py[/bold green] to generate the "
            "grouped bar chart figure ([cyan]accuracy_comparison.png[/cyan]) for Word reports.[/dim tip]\n"
        )
    else:
        run_single_pattern(args.pattern, show_trace=not args.no_trace)


if __name__ == "__main__":
    main()
