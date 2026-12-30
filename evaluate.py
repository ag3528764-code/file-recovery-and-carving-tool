"""Compare original files with recovered files and write an evaluation report.

Usage: python evaluate.py <originals_folder> <recovered_folder>
"""
import sys
from datetime import datetime
from pathlib import Path

LABELS = ["Not recovered", "Partial", "Extra data", "Exact"]   # worst to best


def compare(original, recovered):
    if recovered == original:
        return 3
    if recovered.startswith(original):          # whole file plus junk at the end
        return 2
    if len(recovered) >= 100 and original.startswith(recovered):   # cut short
        return 1
    return 0


def percent(part, total):
    return f"{100 * part / total:.1f}%" if total else "n/a"


def main(original_dir, recovered_dir):
    originals = {p: p.read_bytes() for p in sorted(Path(original_dir).rglob("*"))
                 if p.is_file() and p.stat().st_size > 0}
    outputs = [p for p in Path(recovered_dir).rglob("*") if p.is_file() and p.suffix != ".log"]
    if not originals:
        sys.exit("No original files found.")

    best = {p: 0 for p in originals}
    useful = 0                       # outputs that contain a complete original
    for out in outputs:
        data = out.read_bytes()
        scores = {p: compare(o, data) for p, o in originals.items()}
        for p, score in scores.items():
            best[p] = max(best[p], score)
        useful += max(scores.values()) >= 2

    types = {}
    for p, score in best.items():
        types.setdefault(p.suffix.lower() or "(none)", []).append(score)

    total = len(originals)
    exact = sum(s == 3 for s in best.values())
    complete = sum(s >= 2 for s in best.values())

    lines = [
        "# File Recovery Evaluation Report",
        f"Date: {datetime.now():%Y-%m-%d %H:%M}",
        "",
        "## Overall result",
        "| Measure | Result |",
        "|---|---|",
        f"| Original files | {total} |",
        f"| Exact recovery | {exact} ({percent(exact, total)}) |",
        f"| Complete content (exact or extra data) | {complete} ({percent(complete, total)}) |",
        f"| Recovered output files | {len(outputs)} |",
        f"| Precision (outputs holding a complete original) | {percent(useful, len(outputs))} |",
        "",
        "## Result by file type",
        "| Type | Files | Exact | Extra data | Partial | Not recovered | Exact % |",
        "|---|---|---|---|---|---|---|",
    ]
    for ext, s in sorted(types.items()):
        lines.append(f"| {ext} | {len(s)} | {s.count(3)} | {s.count(2)} | {s.count(1)} "
                     f"| {s.count(0)} | {percent(s.count(3), len(s))} |")
    lines += ["", "## Result by file", "| File | Result |", "|---|---|"]
    lines += [f"| {p.name} | {LABELS[s]} |" for p, s in best.items()]

    report = "\n".join(lines) + "\n"
    Path("evaluation_report.md").write_text(report, encoding="utf-8")
    print(report)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
