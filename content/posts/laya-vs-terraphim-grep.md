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

On 28 December 2026, we compared [Laya](https://github.com/NandhaKishorM/laya) v0.7.0's default English encoder with `terraphim-grep` on 41 public news items and 16 synthetic topic controls. On real news, explicit knowledge-graph matching ranked relevant items better, assigned more topics correctly, and finished in about a ninetieth of the time on CPU. On synthetic controls, Laya came out ahead.

<!-- more -->

## Why we ran this test

Our daily news pipeline pulls public RSS feeds and X posts, tags them with `terraphim-grep`, and groups them into eight topics. Every tag traces back to a concept and its synonyms in a role thesaurus, so it is fast and inspectable. Its weakness is precision: once an item mentions enough matching terms, it clears the score threshold even when the post is hype or commentary.

[Laya](https://github.com/NandhaKishorM/laya) is an Apache-2.0 library for local typed decisions without text generation. You pass an input and structured questions (choose an option, rate on a scale, or estimate whether a statement is true) and get back probabilities. The default English checkpoint (`convaiinnovations/laya`) is a 421M-parameter ModernBERT-large encoder with a decision head. Running offline on CPU made it a sensible candidate to test against our rule-based filter.

An earlier internal test from October 2026 found that a quantised Laya checkpoint judging 49 knowledge and plan notes reached an AUROC of 0.473 in one shot (0.534 when choosing sections to read) and caught none of 7 NO-GO notes. News triage is simpler than plan review, so we fixed a test plan in advance and tried it on public news before ruling it out.

## Setup

We froze the protocol, inputs, labels, and questions before inference:

- **Data:** 41 public items from one day's digest (3 RSS, 38 X; private email items excluded) plus 16 synthetic controls, two per topic.
- **Laya:** v0.7.0 (`convaiinnovations/laya`, default 512-token context), zero-shot on CPU with 4 threads, with no fine-tuning, prompt tuning, or calibration. Each item got one relevance question, one eight-way topic question, and a second topic pass with reversed option order.
- **terraphim-grep:** v1.21.22 expanding role-thesaurus concepts to synonyms, matching on word boundaries, and scoring from role weights, concept weights, and title hits, followed by deterministic topic mapping.

## Relevance

Of the 41 real items, 10 were labelled relevant in the daily review and 31 not relevant. Because every item had already cleared the intake threshold, the recorded keep decision had 100% recall and 24.4% accuracy (31 false positives).

| System | Accuracy | Balanced acc. | Recall | AUROC |
|---|---:|---:|---:|---:|
| Laya (default English) | 51.2% | 54.2% | 60.0% (6/10) | 0.590 |
| terraphim-grep (recorded) | 24.4% | 50.0% | 100.0% (10/10) | 0.753 |
| terraphim-grep (rerun) | 43.9% | 52.7% | 70.0% (7/10) | 0.665 |
| Always not relevant | 75.6% | 50.0% | 0.0% (0/10) | - |

Laya dropped 15 irrelevant items that intake kept, raising raw accuracy over the recorded keep decision. It also missed 4 of 10 relevant items, and its ranking (AUROC 0.590) trailed both the recorded `terraphim-grep` score (0.753) and the rerun score on stored text (0.665). Excluding the 7 items with CJK characters gave 50.0% accuracy and 55.6% recall for Laya.

## Topics and order sensitivity

| Set and system | Correct | Accuracy | Macro-F1 |
|---|---:|---:|---:|
| Real, Laya | 16/41 | 39.0% | 0.324 |
| Real, terraphim-grep (recorded) | 21/41 | 51.2% | 0.503 |
| Real, terraphim-grep (rerun) | 23/41 | 56.1% | 0.520 |
| Real, Laya (reversed) | 15/41 | 36.6% | 0.287 |
| Synthetic, Laya | 13/16 | 81.2% | 0.767 |
| Synthetic, terraphim-grep | 10/16 | 62.5% | 0.614 |
| Synthetic, Laya (reversed) | 9/16 | 56.2% | 0.468 |

Laya beat `terraphim-grep` on the synthetic controls (13/16 vs 10/16), but trailed on real items (16/41 vs 21/41 recorded and 23/41 rerun), just two items above the majority-class baseline (14/41). It never picked `other` on a real item despite 11 of 41 carrying that label, and assigned `fpf-systems-thinking` to 6 real items when none belonged there.

Reversing option order changed 17 of 57 Laya predictions (29.8%), including 13 of 41 real items. Repeated runs with the same order were identical, so the shift came from option position rather than sampling noise.

## Runtime and memory

On 4 CPU threads, Laya took 2.45 s to load, a median of 0.741 s per item for both questions (p95 1.376 s, 41.0 s total for 57 items), and 2.71 GiB peak resident memory. `terraphim-grep` tagged all 57 items in 0.442 s with zero errors. This was a single timing of each, not a controlled speed benchmark.

## Limitations

- **One day of data:** 41 real items, mostly short X posts, is a small sample.
- **Agent-generated labels:** Reference labels came from agents, not humans. The topic annotator had seen the original digest topics, which may favour `terraphim-grep`, and relevance labels came from daily review categories rather than the exact question given to Laya.
- **Default checkpoint only:** Laya's authors describe base checkpoints as starting points for specialisation, not zero-shot engines. We did not fine-tune on Terraphim data, refit temperatures, or test the multilingual, order-invariant, or Vega variants.
- **Loose intake precision:** Keeping 31 irrelevant items out of 41 shows that `terraphim-grep` gives high recall and an explicit audit trail, not automatic precision.

## Takeaway

We are keeping `terraphim-grep` for news intake and topic assignment. In this test, explicit, inspectable knowledge-graph matching held up better than a zero-shot local decision model in a fraction of the time, and errors can be fixed directly in the thesaurus.

That is not a general claim that thesaurus matching beats learned models. Laya is Apache-2.0, runs locally, and handled the synthetic controls well. A fair follow-up would use several days of independently labelled news, separate splits for fine-tuning and calibration, and an option-order check from day one.
