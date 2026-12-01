"""`lerni audit`: the weekly question audit, run in a Claude session (v4.24, rule 5).

`draw` prints a numbered batch, the admin replies with numbers, and `mark` applies them
through the checked bank; `report` estimates the share of bad questions.
"""

from datetime import date
from pathlib import Path

import typer
from rich.console import Console
from rich.table import Table

from lerni.student.audit import MARKS, Audit, estimate
from lerni.student.students import default_data_dir

console = Console()
audit_app = typer.Typer(help="The weekly question audit: a batch to mark, then the estimate.")
DATA = typer.Option(None, "--data", help="The data folder (default: production's).")


def _audit(data: Path | None) -> Audit:
    folder = (data or default_data_dir()).expanduser().resolve()
    if not folder.is_dir():
        console.print(f"No such data folder: {folder}")
        raise typer.Exit(1)
    return Audit(folder)


@audit_app.command("draw")
def draw_cmd(
    username: str,
    new: bool = typer.Option(False, "--new", help="Draw again even if this week has a batch."),
    data: Path = DATA,
) -> None:
    """Print this week's batch: about 10 numbered questions, shuffled (the stratum stays hidden)."""
    audit = _audit(data)
    picks, total = audit.draw(username, date.today(), new=new)
    if not picks:
        console.print("Nothing to check this week: no raced or doubted questions yet.")
        return
    rows = audit.rows(username)
    table = Table(show_lines=True)  # pasted into chat as the numbered table
    for head in ("#", "Goal", "Question", "Choices (✓ Lerni's answer)", "Pick"):
        table.add_column(head)
    for p in picks:
        r = rows.get(p.qid, {})
        choices = " · ".join(  # A, B, C with the answer key ticked
            f"{'ABC'[i]} {c}{' ✓' if i == r.get('key') else ''}"
            for i, c in enumerate(r.get("choices") or [])
        )
        pick = r.get("pick")  # a doubted one never raced
        shown = "ABC"[pick] if isinstance(pick, int) and pick in (0, 1, 2) else "not raced"
        table.add_row(str(p.n), r.get("goal", ""), r.get("question", ""), choices, shown)
    console.print(table)
    console.print(
        f"{len(picks)} of {total} questions this week. Reply: ok, bad, or fix (with why)."
    )


@audit_app.command("mark")
def mark_cmd(
    username: str,
    marks: list[str] = typer.Argument(  # noqa: B008
        None, help='Rows as N=MARK or N=MARK:why, e.g. 3=bad:"the answer is wrong".'
    ),
    rest: str = typer.Option("", "--rest", help="A mark for every row not named (ok)."),
    data: Path = DATA,
) -> None:
    """Apply the admin's marks: ok is kept as Good; bad and fix never race again."""
    parsed: dict[int, tuple[str, str]] = {}  # row number -> (mark, why)
    for item in marks or []:
        number, _, rest_of = item.partition("=")
        word, _, why = rest_of.partition(":")  # the why may hold more colons
        if not number.strip().isdigit() or word.strip().lower() not in MARKS:
            console.print(f"Not a mark: {item!r} (use N=ok, N=bad:why, or N=fix:why).")
            raise typer.Exit(1)
        parsed[int(number)] = (word.strip().lower(), why.strip())
    if rest and rest not in MARKS:
        console.print(f"--rest must be one of: {', '.join(MARKS)}.")
        raise typer.Exit(1)
    audit = _audit(data)
    kept, unused = audit.mark(username, parsed, date.today(), rest=rest)
    console.print(f"Kept {kept} in the bank.")
    done = audit.marked(username)  # a batch counts in the report only once every row is marked
    left = [str(p["n"]) for p in audit.batch(username).get("picks", []) if p["qid"] not in done]
    if left:
        console.print(f"Still to mark: {', '.join(left)} (or add --rest ok).")
    if unused:
        console.print(f"Not in this batch (or not usable): {', '.join(map(str, unused))}.")


@audit_app.command("report")
def report_cmd(data: Path = DATA) -> None:
    """The estimated share of bad raced questions, the targeting's lift, and the blind check."""
    audit = _audit(data)
    e = estimate(audit.ledger.read())  # every student's marked batches
    if not e["marked"]:
        console.print("No fully marked batches yet.")
        return
    share, se = e["share"], e["se"]
    if share is not None:  # ± 1.96 standard errors, clipped to 0–100%
        low, high = max(0.0, share - 1.96 * se), min(1.0, share + 1.96 * se)
        console.print(f"Bad raced questions: {share:.0%} (95% range {low:.0%}–{high:.0%})")
    if e["lift"] is not None:
        console.print(f"Likely-wrong rows are bad {e['lift']:.1f}× as often as the rest")
    if e["doubted_bad"] is not None:
        console.print(f"Blind check's doubts that were really bad: {e['doubted_bad']:.0%}")
    console.print(f"From {e['marked']} marked rows.")
    if e["open"]:
        console.print(f"{e['open']} batch(es) not fully marked yet, so left out.")
