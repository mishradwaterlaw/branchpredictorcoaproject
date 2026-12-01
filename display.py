"""
Display Module.

Renders colored terminal trace tables and accuracy comparison summaries
using the rich library.
"""

from typing import Any
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.text import Text
from rich.align import Align
from rich import box

console = Console()


def render_trace_table(
    trace_records: list[dict[str, Any]],
    pattern_name: str = "",
) -> None:
    """
    Render a rich colored terminal trace table for the given execution records.

    Columns:
    - Cycle
    - Actual
    - 1-bit Guess
    - 1-bit Hit (green ✓ / red ✗)
    - 1-bit State
    - 2-bit Guess
    - 2-bit Hit (green ✓ / red ✗)
    - 2-bit State
    """
    title = f"Branch Predictor Trace Table: [bold cyan]{pattern_name}[/bold cyan]" if pattern_name else "Branch Predictor Trace Table"
    
    table = Table(
        title=title,
        title_style="bold magenta",
        box=box.ROUNDED,
        header_style="bold bright_white on dark_blue",
        show_lines=True,
    )

    table.add_column("Cycle", justify="center", style="dim", no_wrap=True)
    table.add_column("Actual", justify="center", style="bold")
    table.add_column("1-bit Guess", justify="center")
    table.add_column("1-bit Hit", justify="center")
    table.add_column("1-bit State (Before)", justify="center", style="cyan")
    table.add_column("2-bit Guess", justify="center")
    table.add_column("2-bit Hit", justify="center")
    table.add_column("2-bit State (Before)", justify="center", style="cyan")

    for rec in trace_records:
        cycle_str = str(rec["cycle"])
        
        # Color coding for actual and guesses
        actual_style = "[bold green]T[/bold green]" if rec["actual"] == "T" else "[bold yellow]NT[/bold yellow]"
        
        one_guess_style = "[green]T[/green]" if rec["one_bit_guess"] == "T" else "[yellow]NT[/yellow]"
        two_guess_style = "[green]T[/green]" if rec["two_bit_guess"] == "T" else "[yellow]NT[/yellow]"

        # Green checkmark or red cross
        one_hit_sym = "[bold green]✓[/bold green]" if rec["one_bit_hit"] else "[bold red]✗[/bold red]"
        two_hit_sym = "[bold green]✓[/bold green]" if rec["two_bit_hit"] else "[bold red]✗[/bold red]"

        table.add_row(
            cycle_str,
            actual_style,
            one_guess_style,
            one_hit_sym,
            rec["one_bit_state"],
            two_guess_style,
            two_hit_sym,
            rec["two_bit_state"],
        )

    console.print(table)


def render_summary_panel(
    one_bit_acc: float,
    two_bit_acc: float,
    pattern_name: str = "",
) -> None:
    """
    Print a rich summary panel showing final accuracy % for both predictors
    side by side, highlighting the higher one.
    """
    diff = two_bit_acc - one_bit_acc

    # Format accuracy numbers
    one_bit_str = f"{one_bit_acc:.1f}%"
    two_bit_str = f"{two_bit_acc:.1f}%"

    # Determine highlight styles
    if two_bit_acc > one_bit_acc:
        one_card = f"[white]1-Bit Predictor[/white]\n[bold yellow]{one_bit_str}[/bold yellow]"
        two_card = f"[bold white]2-Bit Saturating Counter[/bold white]\n[bold green]{two_bit_str} ★ WINNER[/bold green]"
        status_line = f"[bold green]2-Bit Counter outperformed 1-Bit by +{diff:.1f}% accuracy[/bold green]"
        border_style = "green"
    elif one_bit_acc > two_bit_acc:
        one_card = f"[bold white]1-Bit Predictor[/bold white]\n[bold green]{one_bit_str} ★ WINNER[/bold green]"
        two_card = f"[white]2-Bit Saturating Counter[/white]\n[bold yellow]{two_bit_str}[/bold yellow]"
        status_line = f"[bold yellow]1-Bit Predictor outperformed 2-Bit by +{-diff:.1f}% accuracy[/bold yellow]"
        border_style = "yellow"
    else:
        one_card = f"[white]1-Bit Predictor[/white]\n[bold cyan]{one_bit_str}[/bold cyan]"
        two_card = f"[white]2-Bit Saturating Counter[/white]\n[bold cyan]{two_bit_str}[/bold cyan]"
        status_line = "[bold cyan]Both predictors achieved equal accuracy (TIED)[/bold cyan]"
        border_style = "cyan"

    # Inner side-by-side table
    summary_table = Table.grid(expand=True, padding=(0, 4))
    summary_table.add_column(justify="center", ratio=1)
    summary_table.add_column(justify="center", ratio=1)
    summary_table.add_row(
        Panel(Align.center(one_card), border_style="dim", box=box.ROUNDED),
        Panel(Align.center(two_card), border_style=border_style, box=box.ROUNDED),
    )

    panel_title = f"[bold bright_white]Accuracy Summary: {pattern_name}[/bold bright_white]" if pattern_name else "[bold bright_white]Accuracy Summary[/bold bright_white]"
    
    outer_content = Table.grid(expand=True, padding=(0, 0))
    outer_content.add_column(justify="center")
    outer_content.add_row(summary_table)
    outer_content.add_row(Text(""))
    outer_content.add_row(Align.center(status_line))

    outer_panel = Panel(
        outer_content,
        title=panel_title,
        border_style=border_style,
        box=box.DOUBLE,
        padding=(1, 2),
    )
    console.print(outer_panel)


def render_all_patterns_table(
    summary_records: list[dict[str, Any]],
) -> None:
    """
    Render a comprehensive comparison table for all executed branch patterns.
    """
    table = Table(
        title="[bold bright_white]Comprehensive Branch Predictor Benchmark Comparison[/bold bright_white]",
        title_style="bold magenta",
        box=box.HEAVY_EDGE,
        header_style="bold bright_white on dark_blue",
        show_lines=True,
    )

    table.add_column("Pattern", style="bold cyan", no_wrap=True)
    table.add_column("Description", style="white")
    table.add_column("Cycles", justify="center", style="dim")
    table.add_column("1-Bit Accuracy", justify="center", style="bold")
    table.add_column("2-Bit Accuracy", justify="center", style="bold")
    table.add_column("Advantage", justify="center")
    table.add_column("Verdict", justify="center")

    for rec in summary_records:
        one_acc = rec["one_bit_acc"]
        two_acc = rec["two_bit_acc"]
        diff = two_acc - one_acc

        if diff > 0:
            one_acc_str = f"[yellow]{one_acc:.1f}%[/yellow]"
            two_acc_str = f"[bold green]{two_acc:.1f}%[/bold green]"
            diff_str = f"[bold green]+{diff:.1f}% (2-bit)[/bold green]"
            verdict = "[bold green]2-Bit Wins[/bold green]"
        elif diff < 0:
            one_acc_str = f"[bold green]{one_acc:.1f}%[/bold green]"
            two_acc_str = f"[yellow]{two_acc:.1f}%[/yellow]"
            diff_str = f"[bold yellow]+{-diff:.1f}% (1-bit)[/bold yellow]"
            verdict = "[bold yellow]1-Bit Wins[/bold yellow]"
        else:
            one_acc_str = f"[cyan]{one_acc:.1f}%[/cyan]"
            two_acc_str = f"[cyan]{two_acc:.1f}%[/cyan]"
            diff_str = "[dim]0.0%[/dim]"
            verdict = "[dim cyan]Tie[/dim cyan]"

        table.add_row(
            rec["name"],
            rec.get("description", ""),
            str(rec["cycles"]),
            one_acc_str,
            two_acc_str,
            diff_str,
            verdict,
        )

    console.print(table)
