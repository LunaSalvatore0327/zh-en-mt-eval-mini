# zh-en-mt-eval-mini

A lightweight diagnostic study examining where standard automatic machine translation (MT) metrics—specifically **sentence-level BLEU** and **chrF**—diverge from human translator judgments in Chinese-to-English (`zh→en`) translation.

## Motivation

Surface-level n-gram metrics such as BLEU and chrF remain widely used benchmarks in MT evaluation, yet high lexical or character overlap can mask errors that are critical to human readers and domain specialists. Using a curated mini-dataset drawn from real translation and post-editing cases (civil aviation terminology, live sports commentary, and contextual disambiguation), this repository highlights sentences where automatic scores appear strong despite serious **terminology**, **register**, or **contextual disambiguation** failures.

## Repository Structure

```text
zh-en-mt-eval-mini/
├── data/
│   └── cases.csv          # Curated Zh-En MT cases with human error annotations
├── evaluate.py            # Sentence- and corpus-level BLEU & chrF scoring script
├── requirements.txt       # Python dependency (sacrebleu)
└── README.md
```

## Quick Start

Requires Python 3.9+ and [`sacrebleu`](https://github.com/mjpost/sacrebleu).

```bash
# 1. Create and activate a virtual environment (optional but recommended)
python3 -m venv .venv
source .venv/bin/activate   # On Windows: .venv\Scripts\activate

# 2. Install dependencies
pip install sacrebleu

# 3. Run the evaluation script
python3 evaluate.py --input data/cases.csv
```

The script prints a GitHub-Flavored Markdown table along with corpus-level summary scores and reproducible SacreBLEU signatures.

## Dataset Schema

Each row in `data/cases.csv` contains:

| Column | Description |
|---|---|
| `id` | Case identifier |
| `domain` | Source domain (e.g., `aviation`, `sports`, `contextual_disambiguation`) |
| `source_zh` | Original Chinese sentence |
| `mt_output` | Raw machine translation output (English) |
| `reference` | Human reference translation (English) |
| `error_type` | Primary human-annotated error category (`terminology`, `register`, `contextual disambiguation`) |
| `human_note` | Brief translator explanation of why the error matters in context |

## Evaluation Results

Generated with `python evaluate.py --input data/cases.csv` (sacrebleu 2.6.0, tokenizer `13a`).

| ID | Domain | Error Type | BLEU | chrF | MT Output | Reference | Human Note |
|---:|---|---|---:|---:|---|---|---|
| 1 | aviation | `terminology` | 19.16 | 55.91 | The aircraft is waiting at the runway holding point for takeoff permission | The aircraft is holding short of the runway for takeoff clearance | ICAO phraseology requires "holding short" and "clearance"; MT uses non-standard "waiting" and "permission" |
| 2 | aviation | `terminology` | 49.62 | 66.13 | Due to thunderstorms the flight was rerouted to a backup airport | Due to thunderstorms the flight was diverted to an alternate airport | "alternate airport" is the ICAO Annex 14 regulatory term; "backup airport" is non-standard |
| 3 | aviation | `terminology` | 47.99 | 76.98 | The controller instructed the flight to set the transponder code 7700 | The controller instructed the flight to squawk 7700 | "squawk" is the standard ATC verb for setting a transponder code; MT uses a descriptive paraphrase |
| 4 | aviation | `terminology` | 19.64 | 66.88 | The controller allowed the flight to approach | The controller cleared the flight for approach | "cleared for approach" is standard ATC phrase; "allowed to approach" is non-standard and omits the regulatory verb "cleared" |
| 5 | sports | `register` | 6.57 | 22.02 | He scored a three-pointer before the final whistle | He drained a buzzer-beating three | Sports commentary uses dynamic verbs like "drained" and "buzzer-beating"; MT is overly literal and formal |
| 6 | sports | `register` | 70.71 | 80.67 | The forward completed a hat trick in the second half | The forward notched a hat trick in the second half | "notched" is natural in sports register; "completed" is overly formal and flat |
| 7 | sports | `register` | 4.20 | 17.56 | He showed excellent ability to handle pressure at crucial moments | He was clutch when it mattered most | "clutch" is the idiomatic sports adjective for performing under pressure; MT uses a verbose literal paraphrase |
| 8 | sports | `register` | 14.99 | 39.71 | This match turned into a victory with a large score difference | This game turned into a blowout | "blowout" is the standard sports idiom; MT translation is unnaturally verbose and loses register entirely |
| 9 | contextual_disambiguation | `contextual disambiguation` | 51.93 | 75.05 | A memorial ceremony is held at the zero point every September | A memorial ceremony is held at Ground Zero every September | "归零地" is the Chinese name for the 9/11 memorial site "Ground Zero"; MT translates it literally as "zero point" |
| 10 | contextual_disambiguation | `contextual disambiguation` | 58.77 | 79.03 | Scientists measured radiation levels at Ground Zero of the nuclear explosion | Scientists measured radiation levels at the hypocenter of the nuclear explosion | "原爆点" means "hypocenter" in nuclear context; MT incorrectly uses "Ground Zero" which primarily refers to the 9/11 site in English |
| 11 | contextual_disambiguation | `contextual disambiguation` | 23.36 | 76.44 | The system will restart at Ground Zero after maintenance | The system will reset and restart after maintenance | "归零" here means "reset" (return to zero state); MT over-translates it as the proper noun "Ground Zero" |
| 12 | general | `none` | 59.46 | 77.07 | The airline opened ten new routes last year | The airline launched ten new routes last year | Accurate translation with only minor lexical variation; serves as control case |
| 13 | general | `none` | 20.16 | 50.36 | The match will start at three o'clock tomorrow afternoon | The game will start at 3 PM tomorrow | Accurate translation; minor formatting difference in time expression; serves as control case |

**Corpus-level summary (13 sentences):** BLEU = `34.89` | chrF = `63.45`

<details>
<summary>SacreBLEU signatures</summary>

- Sentence BLEU: `nrefs:1|case:mixed|eff:yes|tok:13a|smooth:exp|version:2.6.0`
- Corpus BLEU: `nrefs:1|case:mixed|eff:no|tok:13a|smooth:exp|version:2.6.0`
- chrF: `nrefs:1|case:mixed|eff:yes|nc:6|nw:0|space:no|version:2.6.0`

</details>

## Key Observations

- **High chrF, critical terminology error (Case 3):** chrF = 76.98 — the fourth-highest among all 13 sentences — yet the MT output completely misses the standard ATC verb "squawk," replacing it with a descriptive paraphrase ("set the transponder code"). The high score is driven by overlapping surrounding syntax; the single critical domain term is invisible to character n-gram overlap.

- **Highest BLEU in the dataset, clear register mismatch (Case 6):** BLEU = 70.71 and chrF = 80.67 — the highest scores overall — despite a definitive register error: "completed" (formal/neutral) vs. "notched" (sports register). The near-perfect lexical overlap on all other tokens inflates both metrics, masking the fact that the MT output would sound unnatural in live sports commentary.

- **Contextual disambiguation failure with high chrF (Case 10 & 11):** Case 10 scores chrF = 79.03 and Case 11 scores chrF = 76.44, both among the top five sentences — yet both contain severe contextual errors. In Case 10, "hypocenter" (nuclear context) is mistranslated as "Ground Zero" (9/11 proper noun); in Case 11, the verb "reset" is over-translated as the proper noun "Ground Zero." Surface-level metrics cannot distinguish between contextually appropriate and inappropriate renderings of polysemous expressions.

- **Metric–human divergence confirmed by controls (Case 12 vs. Case 3):** Case 12, an accurate translation flagged as `none`, scores chrF = 77.07 — nearly identical to Case 3's 76.98 (a critical ATC terminology error). This demonstrates that BLEU and chrF alone cannot reliably separate acceptable translations from those containing serious domain-specific errors.

## Methodology & Reproducibility

- Scores are computed with [`sacrebleu`](https://github.com/mjpost/sacrebleu) using the default English `13a` tokenizer.
- Sentence-level BLEU enables `effective_order=True` (SacreBLEU's recommended setting for sentence-level scoring to handle zero higher-order n-gram matches).
- Full SacreBLEU version and parameter signatures are printed at runtime to ensure reproducibility.

## References

- Post, M. (2018). A Call for Clarity in Reporting BLEU Scores. *Proceedings of the Third Conference on Machine Translation (WMT)*, 186–191. [`mjpost/sacrebleu`](https://github.com/mjpost/sacrebleu)
