# Laya news classification results

Data: 41 public items from the 28 Dec 2026 digest (3 RSS, 38 X), plus 16 synthetic topic controls, two per topic. All 8 Fastmail items were excluded. The protocol was frozen on 28 Dec 2026 at 12:45 GMT, before inference. Model: convaiinnovations/laya at Hugging Face revision ed6524f5ce8961e6b8dbd25004fa9b8ac8e80ec5, default context limits, no fine-tuning or prompt tuning. Inference ran offline on CPU in a virtualenv with a cleared environment and a 40-minute timeout. No paid API was used. An earlier attempt on bigbox failed before inference because its sandbox could not resolve GitHub.

## exp-laya-news-relevance

| System | TP | FP | FN | TN | Accuracy | Balanced accuracy | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Laya | 6 | 16 | 4 | 15 | 51.2% | 54.2% | 27.3% | 60.0% | 0.375 |
| terraphim-grep, recorded production decision | 10 | 31 | 0 | 0 | 24.4% | 50.0% | 24.4% | 100.0% | 0.392 |
| terraphim-grep, rerun on stored text | 7 | 20 | 3 | 11 | 43.9% | 52.7% | 25.9% | 70.0% | 0.378 |
| Always not relevant | 0 | 0 | 10 | 31 | 75.6% | 50.0% | 0.0% | 0.0% | 0.000 |

AUROC: Laya 0.590, recorded terraphim-grep score 0.753, rerun terraphim-grep score 0.665. Laya Brier score 0.270; 10-bin ECE 0.143.

Laya's accuracy minus the recorded terraphim-grep accuracy was +26.8 percentage points (paired bootstrap 95% interval +7.3 to +46.3). Laya alone was correct on 15 items and the recorded baseline alone on 4. Using forced predictions at a relevance probability threshold of 0.5, Laya classified 15 irrelevant items retained by intake as irrelevant. It also classified 4 of 10 relevant items as irrelevant. At the configured confidence threshold of 0.8, it abstained on 39 of 41 relevance questions.

On the 34 items without CJK characters, Laya accuracy was 50.0%, balanced accuracy 51.8% and recall 55.6%; recorded terraphim-grep accuracy was 26.5%. Only 2/41 relevance predictions reached confidence 0.8; all 2 were correct.

Criteria:

- accuracy at least 0.75: **fail**
- balanced accuracy at least 0.75: **fail**
- recall at least 0.80: **fail**
- auroc above terraphim: **fail**
- ece at most 0.15: **pass**
- repeat consistent: **pass**

Verdict: **not supported**. Keep the existing intake filter.

## exp-laya-news-topics

| Set and system | Correct | Accuracy | Macro-F1 |
|---|---:|---:|---:|
| Real, Laya | 16/41 | 39.0% | 0.324 |
| Real, terraphim-grep recorded | 21/41 | 51.2% | 0.503 |
| Real, terraphim-grep rerun | 23/41 | 56.1% | 0.520 |
| Real, always multi-agent-orchestration | 14/41 | 34.1% | 0.073 |
| Real, Laya reversed options | 15/41 | 36.6% | 0.287 |
| Synthetic, Laya | 13/16 | 81.2% | 0.767 |
| Synthetic, terraphim-grep | 10/16 | 62.5% | 0.614 |
| Synthetic, Laya reversed options | 9/16 | 56.2% | 0.468 |

Laya's real-item accuracy minus the primary baseline was -12.2 percentage points (paired bootstrap 95% interval -26.8 to +2.4). Laya alone was correct on 3 real items and the baseline alone on 8.

The reversed-option pass changed 17/57 topic predictions (29.8%), including 13/41 real items. Repeated predictions were consistent on the checked subset. Because the reversed pass omitted the relevance question, the experiment does not isolate the effect of option order. Real-item topic ECE was 0.160. Only 3/41 real topic predictions reached confidence 0.8, with accuracy 66.7%. Laya never assigned "other" to a real item, although 11 of 41 real items had that reference label; it assigned fpf-systems-thinking to 6 real items, none of which had that reference label.

Laya agreed with the stored digest topics on 48.8% of real items. The rerun terraphim-grep topics agreed with the primary baseline on 80.5%.

Criteria:

- real accuracy at least 0.70: **fail**
- real accuracy above terraphim: **fail**
- real macro f1 above terraphim: **fail**
- synthetic accuracy at least 0.75: **pass**
- synthetic accuracy at least terraphim: **pass**
- reversal changes at most 20 percent: **fail**
- repeat consistent: **pass**

Verdict: **not supported**. Laya did better on the simple synthetic controls, but was worse than terraphim-grep on real news and exceeded the reversed-pass change limit (which does not isolate option order).

## Runtime and verification

The run used Laya 0.7.0, PyTorch 2.16.0+cpu, Python 3.13.5, CPU and 4 threads. Model loading took 2.45 s. Across 57 items, answering both questions took a median of 0.741 s per item, p95 1.376 s, and 41.0 s in total. Peak resident memory was 2.71 GiB. No input was truncated. The saved terraphim-grep baseline tagged all 57 items in 0.442 s with no errors.

Repeating the first five items gave identical topics and relevance probabilities. A separate fresh process reproduced the original and reversed predictions for six other items (three real, three synthetic) exactly. An independent script recomputed the main metrics and verdicts; all 16 checks passed, including the frozen-file and model hashes. Rerunning the terraphim-grep baseline produced identical item results.

## Limitations

The sample covers one day, and most real items came from X. Reference labels were generated by agents, not humans. The topic annotator had seen the original topics, which may favour the existing baseline. The relevance labels reflect the daily review's categories, which are not exactly the same question as the one given to Laya. Only the default English checkpoint was tested; the multilingual checkpoint, fine-tuned checkpoints and the optional Vega engine were not.

Decision: do not change the digest pipeline.
