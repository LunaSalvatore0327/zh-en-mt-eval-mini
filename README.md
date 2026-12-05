# zh-en-mt-eval-mini

A lightweight diagnostic pilot exploring where standard automatic machine translation (MT) metrics—specifically **sentence-level BLEU** and **chrF**—may diverge from manual translator judgements on constructed Chinese-to-English (`zh→en`) examples.

## Motivation

Surface-level n-gram metrics such as BLEU and chrF remain widely used in MT evaluation, yet high lexical or character overlap can mask domain-specific issues that matter to human translators. Using a 13-sentence constructed diagnostic set modelled on domain-specific translation scenarios (civil aviation terminology, sports commentary post-editing, and contextual disambiguation), this repository illustrates cases where automatic surface scores appear high alongside manual author annotations for **terminology**, **register**, or **contextual disambiguation**.

## Repository Structure

```text
zh-en-mt-eval-mini/
├── data/
│   └── cases.csv          # 13 constructed Zh-En diagnostic cases with exploratory author annotations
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
| `domain` | Scenario domain (e.g., `aviation`, `sports`, `contextual_disambiguation`) |
| `source_zh` | Constructed Chinese source sentence |
| `mt_output` | Candidate English translation (constructed diagnostic example) |
| `reference` | Human reference translation (English) |
| `error_type` | Primary exploratory author label (`terminology`, `register`, `contextual disambiguation`, or `none`) |
| `human_note` | Brief translator rationale explaining the lexical, register, or contextual contrast |

## Evaluation Results

Generated with `python evaluate.py --input data/cases.csv` (sacrebleu 2.6.0, tokenizer `13a`).

| ID | Domain | Error Type | BLEU | chrF | Candidate Output | Reference | Author Note |
|---:|---|---|---:|---:|---|---|---|
| 1 | aviation | `terminology` | 19.16 | 55.91 | The aircraft is waiting at the runway holding point for takeoff permission | The aircraft is holding short of the runway for takeoff clearance | ICAO phraseology requires "holding short" and "clearance"; candidate uses non-standard "waiting" and "permission" |
| 2 | aviation | `terminology` | 49.62 | 66.13 | Due to thunderstorms the flight was rerouted to a backup airport | Due to thunderstorms the flight was diverted to an alternate airport | "alternate airport" is the ICAO Annex 14 regulatory term; "backup airport" is non-standard |
| 3 | aviation | `terminology` | 47.99 | 76.98 | The controller instructed the flight to set the transponder code 7700 | The controller instructed the flight to squawk 7700 | "squawk" is the standard ATC verb for setting a transponder code; candidate uses a descriptive paraphrase |
| 4 | aviation | `terminology` | 19.64 | 66.88 | The controller allowed the flight to approach | The controller cleared the flight for approach | "cleared for approach" is standard ATC phraseology; "allowed to approach" omits the regulatory verb "cleared" |
| 5 | sports | `register` | 6.57 | 22.02 | He scored a three-pointer before the final whistle | He drained a buzzer-beating three | Live basketball commentary favours dynamic expressions like "drained" and "buzzer-beating"; candidate is literal and neutral |
| 6 | sports | `register` | 70.71 | 80.67 | The forward completed a hat trick in the second half | The forward notched a hat trick in the second half | Stylistic/register contrast: "completed a hat trick" is acceptable in standard sports reporting, while "notched" reflects more colloquial live commentary |
| 7 | sports | `register` | 4.20 | 17.56 | He showed excellent ability to handle pressure at crucial moments | He was clutch when it mattered most | "clutch" is the idiomatic sports adjective for performing under pressure; candidate uses a verbose literal paraphrase |
| 8 | sports | `register` | 14.99 | 39.71 | This match turned into a victory with a large score difference | This game turned into a blowout | "blowout" is the standard sports idiom; candidate is verbose and loses sports register |
| 9 | contextual_disambiguation | `contextual disambiguation` | 51.93 | 75.05 | A memorial ceremony is held at the zero point every September | A memorial ceremony is held at Ground Zero every September | "归零地" refers to the 9/11 memorial site ("Ground Zero"); candidate translates it literally as "zero point" |
| 10 | contextual_disambiguation | `contextual disambiguation` | 58.77 | 79.03 | Scientists measured radiation levels at Ground Zero of the nuclear explosion | Scientists measured radiation levels at the hypocenter of the nuclear explosion | While "ground zero" is a valid dictionary sense for a nuclear blast centre, technical reporting typically prefers "hypocenter", and capitalised "Ground Zero" can evoke the 9/11 proper-noun sense |
| 11 | contextual_disambiguation | `contextual disambiguation` | 23.36 | 76.44 | The system will restart at Ground Zero after maintenance | The system will reset and restart after maintenance | "归零" here means "reset" (return to zero state); candidate over-translates it as the proper noun "Ground Zero" |
| 12 | general | `none` | 59.46 | 77.07 | The airline opened ten new routes last year | The airline launched ten new routes last year | Accurate translation with minor lexical variation; serves as a control case |
| 13 | general | `none` | 20.16 | 50.36 | The match will start at three o'clock tomorrow afternoon | The game will start at 3 PM tomorrow | Accurate translation with minor time-formatting variation; serves as a control case |

**Corpus-level summary (13 constructed sentences):** BLEU = `34.89` | chrF = `63.45`

<details>
<summary>SacreBLEU signatures</summary>

- Sentence BLEU: `nrefs:1|case:mixed|eff:yes|tok:13a|smooth:exp|version:2.6.0`
- Corpus BLEU: `nrefs:1|case:mixed|eff:no|tok:13a|smooth:exp|version:2.6.0`
- chrF: `nrefs:1|case:mixed|eff:yes|nc:6|nw:0|space:no|version:2.6.0`

</details>

## Key Observations

- **High chrF alongside a domain terminology error (Case 3):** chrF = 76.98 — among the highest in this set — even though the candidate misses the standard ATC verb "squawk," replacing it with a descriptive paraphrase ("set the transponder code"). Overlapping surrounding syntax drives the character n-gram score upward.

- **Contextual disambiguation failures with high chrF (Cases 9 & 11):** Case 9 (`zero point` for the 9/11 site "Ground Zero", chrF = 75.05) and Case 11 (over-translating the verb `归零` / "reset" as the proper noun "Ground Zero", chrF = 76.44) both score near the top of the set despite clear contextual errors. Case 10 (chrF = 79.03) further illustrates a subtler capitalisation and technical-register preference ("Ground Zero" vs. "hypocenter").

- **Minor stylistic preference vs. critical terminology error (Cases 6 & 12 vs. Case 3):** Case 6 (a minor commentary-register preference, BLEU = 70.71 / chrF = 80.67) and Case 12 (an accurate control sentence, chrF = 77.07) receive chrF scores close to Case 3 (76.98), illustrating why surface n-gram overlap alone cannot easily separate benign lexical variation from domain-critical terminology mistakes.

## Methodology, Scope & Limitations

- **Implementation & reproducibility:** Scores are computed with [`sacrebleu`](https://github.com/mjpost/sacrebleu) using the default English `13a` tokenizer, with `effective_order=True` for sentence-level BLEU; full version and parameter signatures are printed at runtime.
- **Scope:** This repository is a small exploratory implementation and diagnostic exercise built on 13 constructed examples and single-author annotations. It does not claim to be a benchmark corpus or to establish general conclusions about metric performance.
- **Metric granularity:** BLEU and chrF were originally designed for corpus-level evaluation; sentence-level scores are sensitive to single-reference phrasing and are examined here only to motivate further study of human–metric alignment.

## References

- Papineni, K., Roukos, S., Ward, T., & Zhu, W.-J. (2002). BLEU: a Method for Automatic Evaluation of Machine Translation. *Proceedings of the 40th Annual Meeting of the Association for Computational Linguistics (ACL)*, 311–318.
- Post, M. (2018). A Call for Clarity in Reporting BLEU Scores. *Proceedings of the Third Conference on Machine Translation (WMT)*, 186–191. [`mjpost/sacrebleu`](https://github.com/mjpost/sacrebleu)
