+++
title="Laya vs terraphim-grep: Testing a Local Decision Model Against Explicit Knowledge Graphs"
description="A frozen-protocol comparison of Laya v0.7.0 and terraphim-grep on news relevance and topic assignment, with runtime figures and limitations."
date=2026-12-28

[taxonomies]
categories = ["Technical"]
tags = ["Terraphim", "terraphim-grep", "knowledge-graph", "evaluation", "comparison", "laya"]

[extra]
toc = true
comments = true
+++

On 28 December 2026, we compared [Laya](https://github.com/NandhaKishorM/laya) v0.7.0's default English encoder with `terraphim-grep` on 41 public news items and 16 synthetic topic controls. On the real items, all of which had already passed `terraphim-grep` intake, explicit knowledge-graph matching ranked relevant items better and assigned more topics correctly. Across the combined set of 57 items, it ran about 93 times faster on CPU (0.442 s against 41.0 s). On the synthetic controls, Laya assigned more topics correctly.

<!-- more -->

## Why we ran this test

Our daily news pipeline pulls public RSS feeds and X posts, tags them with `terraphim-grep`, and groups them into eight topics. Every tag traces back to a concept and its synonyms in a role thesaurus, so it is fast and inspectable. Its weakness is precision: once an item mentions enough matching terms, it clears the score threshold even when the post is hype or commentary.

[Laya](https://github.com/NandhaKishorM/laya) is an Apache-2.0 library for local typed decisions without text generation. You pass an input and structured questions (choose an option, rate on a scale, or estimate whether a statement is true) and get back probabilities. The default English checkpoint (`convaiinnovations/laya`) is a 421M-parameter ModernBERT-large encoder with a decision head. Running offline on CPU made it a sensible candidate to test against our rule-based filter.

An earlier internal test from October 2026 found that a quantised Laya checkpoint judging 49 knowledge and plan notes reached an AUROC of 0.473 in one shot (0.534 when choosing sections to read) and caught none of 7 NO-GO notes. News triage is simpler than plan review, so we fixed a test plan in advance and tried it on public news before ruling it out.

## Setup

We froze the [protocol](/data/laya-vs-terraphim-grep/experiment/protocol.md), [inputs](/data/laya-vs-terraphim-grep/experiment/inputs.json), [labels](/data/laya-vs-terraphim-grep/experiment/labels.json), [questions](/data/laya-vs-terraphim-grep/experiment/questions.json), and [reversed option order](/data/laya-vs-terraphim-grep/experiment/questions-reversed.json) before inference:

- **Data:** 41 public items from one day's digest (3 RSS, 38 X; private email items excluded), every one of which had already passed the `terraphim-grep` intake threshold, plus 16 synthetic controls, two per topic.
- **Laya:** v0.7.0 (`convaiinnovations/laya`, default 512-token context), zero-shot on CPU with 4 threads, with no fine-tuning, prompt tuning, or calibration. Each item got one relevance question, one eight-way topic question, and a second, topic-only pass with reversed option order.
- **terraphim-grep:** v1.21.22 expanding role-thesaurus concepts to synonyms, matching on word boundaries, and scoring from role weights, concept weights, and title hits, followed by deterministic topic mapping.

The comparison scores Laya's forced predictions irrespective of abstention: an item counts as relevant at a relevance probability of 0.5 or more, and takes the highest-probability topic. At the configured confidence threshold (`min_confidence=0.8`), Laya marked 39 of 41 real relevance answers and 38 of 41 real topic answers as abstained, so it covered only 2 and 3 real items respectively.

## Relevance

Of the 41 real items, 10 were labelled relevant in the daily review and 31 not relevant. Because every item had already cleared the intake threshold, items that intake rejected are absent from the evaluation. The recorded keep decision therefore had 24.4% precision and accuracy (31 false positives), and its 100% recall is only conditional retention within the accepted sample. It is not intake recall and says nothing about the intake false-negative rate. All recall and AUROC figures below are likewise conditional on this sample.

<div class="table-scroll" tabindex="0" role="region" aria-label="Relevance results by system, scrollable table">

| System | Accuracy | Balanced acc. | Recall (accepted sample) | AUROC |
|---|---:|---:|---:|---:|
| Laya (default English) | 51.2% | 54.2% | 60.0% (6/10) | 0.590 |
| terraphim-grep (recorded) | 24.4% | 50.0% | 100.0% (10/10, conditional retention) | 0.753 |
| terraphim-grep (rerun) | 43.9% | 52.7% | 70.0% (7/10) | 0.665 |
| Always not relevant | 75.6% | 50.0% | 0.0% (0/10) | - |

</div>

Laya's forced predictions dropped 15 irrelevant items that intake kept, raising raw accuracy over the recorded keep decision. It also missed 4 of 10 relevant items, and its ranking (AUROC 0.590) trailed both the recorded `terraphim-grep` score (0.753) and the rerun score on stored text (0.665). Excluding the 7 items with CJK characters gave 50.0% accuracy and 55.6% recall for Laya.

The two `terraphim-grep` rows come from different runs. "Recorded" is the score and keep decision stored in the digest, held in [labels.json](/data/laya-vs-terraphim-grep/experiment/labels.json). "Rerun" is [baseline.py](/data/laya-vs-terraphim-grep/experiment/baseline.py) tagging the stored title and snippet again and applying the pipeline's threshold, with results in [baseline.json](/data/laya-vs-terraphim-grep/experiment/results/baseline.json). Of the 41 scores, 23 differ, all of them lower in the rerun, and the rerun kept 27 items against all 41 in the recorded decision. The package does not capture the exact input or configuration used at intake, so it cannot show why the scores differ.

## Topics and order sensitivity

<div class="table-scroll" tabindex="0" role="region" aria-label="Topic results by set and system, scrollable table">

| Set and system | Correct | Accuracy | Macro-F1 |
|---|---:|---:|---:|
| Real, Laya | 16/41 | 39.0% | 0.324 |
| Real, terraphim-grep (recorded) | 21/41 | 51.2% | 0.503 |
| Real, terraphim-grep (rerun) | 23/41 | 56.1% | 0.520 |
| Real, Laya (reversed) | 15/41 | 36.6% | 0.287 |
| Synthetic, Laya | 13/16 | 81.2% | 0.767 |
| Synthetic, terraphim-grep | 10/16 | 62.5% | 0.614 |
| Synthetic, Laya (reversed) | 9/16 | 56.2% | 0.468 |

</div>

Laya beat `terraphim-grep` on the synthetic controls (13/16 vs 10/16), but trailed on real items (16/41 vs 21/41 recorded and 23/41 rerun), just two items above the majority-class baseline (14/41). It never picked `other` on a real item despite 11 of 41 carrying that label, and assigned `fpf-systems-thinking` to 6 real items when none belonged there.

The reversed-option pass changed 17 of 57 topic predictions (29.8%), including 13 of 41 real items. Repeated predictions were consistent on the checked subset. Because the reversed pass omitted the relevance question, the experiment does not isolate the effect of option order.

## Runtime and memory

On 4 CPU threads, Laya took 2.45 s to load, a median of 0.741 s per item for both questions (p95 1.376 s, 41.0 s total for 57 items), and 2.71 GiB peak resident memory. `terraphim-grep` tagged all 57 items in 0.442 s with zero errors, about 93 times faster. Both totals cover the 41 real and 16 synthetic items together; `terraphim-grep` was timed as one batch, so there is no separate real-news comparison. This was a single timing of each, not a controlled speed benchmark.

## Reproducibility

The test used Laya commit [`e61e9238bb45e4b75543104b429bff61e9ef8170`](https://github.com/NandhaKishorM/laya/tree/e61e9238bb45e4b75543104b429bff61e9ef8170) and Hugging Face model `convaiinnovations/laya` at revision `ed6524f5ce8961e6b8dbd25004fa9b8ac8e80ec5`. The evaluation package contains:

- **Method:** [README](/data/laya-vs-terraphim-grep/experiment/README.md), [protocol](/data/laya-vs-terraphim-grep/experiment/protocol.md), [freeze time](/data/laya-vs-terraphim-grep/experiment/frozen-at.txt), and [checksums](/data/laya-vs-terraphim-grep/experiment/frozen.sha256).
- **Inputs:** [items](/data/laya-vs-terraphim-grep/experiment/inputs.json), [labels](/data/laya-vs-terraphim-grep/experiment/labels.json), [questions](/data/laya-vs-terraphim-grep/experiment/questions.json), and [reversed option order](/data/laya-vs-terraphim-grep/experiment/questions-reversed.json).
- **Raw outputs:** [Laya predictions](/data/laya-vs-terraphim-grep/experiment/results/predictions.jsonl), [reversed-order predictions](/data/laya-vs-terraphim-grep/experiment/results/reversed.json), [repeat run](/data/laya-vs-terraphim-grep/experiment/results/repeat.json), [fresh-process recheck](/data/laya-vs-terraphim-grep/experiment/results/recheck.json), and the [terraphim-grep rerun](/data/laya-vs-terraphim-grep/experiment/results/baseline.json).
- **Results:** [report](/data/laya-vs-terraphim-grep/results.md), [metrics](/data/laya-vs-terraphim-grep/experiment/results/metrics.json), [recorded verification](/data/laya-vs-terraphim-grep/experiment/results/verification.json), and [environment, timings, and model file hashes](/data/laya-vs-terraphim-grep/experiment/results/metadata.json).
- **Scripts:** [setup-run.sh](/data/laya-vs-terraphim-grep/experiment/setup-run.sh), [run_laya.py](/data/laya-vs-terraphim-grep/experiment/run_laya.py), [baseline.py](/data/laya-vs-terraphim-grep/experiment/baseline.py), [recheck.py](/data/laya-vs-terraphim-grep/experiment/recheck.py), [evaluate.py](/data/laya-vs-terraphim-grep/experiment/evaluate.py), and [verify.py](/data/laya-vs-terraphim-grep/experiment/verify.py).

The Python scripts were edited after the run to pass a lint gate. The [publication changes](/data/laya-vs-terraphim-grep/PUBLICATION-CHANGES.md), a [diff that restores the originals](/data/laya-vs-terraphim-grep/restore-original-scripts.diff), and the [original checksum manifest](/data/laya-vs-terraphim-grep/experiment/frozen.sha256.original) record the difference.

To recompute the metrics from the saved predictions, work on a copy, because both scripts overwrite files in `results/`:

```bash
git clone https://github.com/terraphim/terraphim.ai
cp -r terraphim.ai/static/data/laya-vs-terraphim-grep laya-eval
cd laya-eval/experiment
sha256sum -c frozen.sha256
python3 evaluate.py
python3 verify.py
```

This does not rerun either classifier. From the public files, `verify.py` runs 13 checks. The recorded verification has 16: the other three compare the inputs and labels with the private source digest and hash the downloaded model files, and are skipped when those are absent.

[setup-run.sh](/data/laya-vs-terraphim-grep/experiment/setup-run.sh) repeats the Laya inference and needs network access to fetch the code and model; it does not pin the Python dependencies. `baseline.py` and `recheck.py` depend on paths in our original workspace, and the role thesaurus and topic-mapping script are not included, so the `terraphim-grep` baseline cannot be rerun from this package.

## Limitations

- **One day of data:** 41 real items, mostly short X posts, is a small sample.
- **Accepted items only:** Every real item had passed `terraphim-grep` intake, so relevant items that intake rejected were never seen and intake recall was not measured.
- **Agent-generated labels:** Reference labels came from agents, not humans. The topic annotator had seen the original digest topics, which may favour `terraphim-grep`, and relevance labels came from daily review categories rather than the exact question given to Laya.
- **Default checkpoint only:** Laya's authors describe base checkpoints as starting points for specialisation, not zero-shot engines. We did not fine-tune on Terraphim data, refit temperatures, or test the multilingual, order-invariant, or Vega variants.
- **Loose intake precision:** 31 of the 41 accepted items were not relevant (24.4% precision). `terraphim-grep` gives an explicit audit trail, not automatic precision.

## Takeaway

We are keeping `terraphim-grep` for news intake and topic assignment. Among items that intake had already accepted, explicit, inspectable knowledge-graph matching ranked relevance and assigned topics better than a zero-shot local decision model, and errors can be fixed directly in the thesaurus. This test did not measure how many relevant items intake misses.

That is not a general claim that thesaurus matching beats learned models. Laya is Apache-2.0, runs locally, and handled the synthetic controls well. A fair follow-up would use several days of independently labelled news, separate splits for fine-tuning and calibration, and an option-order check that changes nothing but the order.
