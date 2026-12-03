"""Sentence-level BLEU and chrF evaluation for Zh-En MT error analysis.

Usage:
    python evaluate.py --input data/cases.csv
"""

from __future__ import annotations

import argparse
import csv
from pathlib import Path
from typing import Dict, List

from sacrebleu.metrics import BLEU, CHRF


def load_cases(csv_path: Path) -> List[Dict[str, str]]:
    """Load translation evaluation cases from a UTF-8 CSV file."""
    with csv_path.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def escape_md(text: str) -> str:
    """Escape pipe characters and newlines for clean Markdown table cells."""
    return text.replace("|", "\\|").replace("\n", " ").strip()


def evaluate_cases(cases: List[Dict[str, str]]) -> str:
    """Compute sentence- and corpus-level BLEU/chrF and format a Markdown report."""
    # effective_order=True is recommended by SacreBLEU for sentence-level BLEU.
    sent_bleu = BLEU(effective_order=True)
    corp_bleu = BLEU()
    chrf = CHRF()

    lines = [
        "| ID | Domain | Error Type | BLEU | chrF | MT Output | Reference | Human Note |",
        "|---:|---|---|---:|---:|---|---|---|",
    ]

    hypotheses: List[str] = []
    references: List[str] = []

    for row in cases:
        hyp = row["mt_output"].strip()
        ref = row["reference"].strip()
        hypotheses.append(hyp)
        references.append(ref)

        b_score = sent_bleu.sentence_score(hyp, [ref]).score
        c_score = chrf.sentence_score(hyp, [ref]).score

        lines.append(
            f"| {escape_md(row['id'])} "
            f"| {escape_md(row['domain'])} "
            f"| `{escape_md(row['error_type'])}` "
            f"| {b_score:.2f} "
            f"| {c_score:.2f} "
            f"| {escape_md(hyp)} "
            f"| {escape_md(ref)} "
            f"| {escape_md(row['human_note'])} |"
        )

    corpus_b = corp_bleu.corpus_score(hypotheses, [references]).score
    corpus_c = chrf.corpus_score(hypotheses, [references]).score

    lines.extend(
        [
            "",
            f"**Corpus-level summary ({len(cases)} sentences):** "
            f"BLEU = `{corpus_b:.2f}` | chrF = `{corpus_c:.2f}`",
            "",
            "**SacreBLEU signatures:**",
            f"- Sentence BLEU: `{sent_bleu.get_signature()}`",
            f"- Corpus BLEU: `{corp_bleu.get_signature()}`",
            f"- chrF: `{chrf.get_signature()}`",
        ]
    )
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Compute sentence-level BLEU and chrF scores for Zh-En MT cases."
    )
    parser.add_argument(
        "--input",
        type=Path,
        default=Path("data/cases.csv"),
        help="Path to the input CSV file (default: data/cases.csv).",
    )
    args = parser.parse_args()

    cases = load_cases(args.input)
    if not cases:
        raise SystemExit(f"No rows found in {args.input}")

    print(evaluate_cases(cases))


if __name__ == "__main__":
    main()
