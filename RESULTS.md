# RevalBench results

Each case is scored once. A pair scores only when both answers pass validation and both classifications are right. All records are fictional. These are independent local measurements.

B1 applies hand-written rules to the visible records. B2 uses the base Qwen model with the full policy and schema. B3 adds explicit decision and citation guidance plus five training demonstrations. M1 denotes the adapted model under B2 prompting.

## Validation

These 100 rows were used before freezing the test. An early eight-row generation trial hit a shorter token cap. The final configuration allows 384 new tokens and requests concise output for both neural baselines.

| Run | Accuracy | 95% interval | Macro F1 | Both right | Exact IDs | JSON syntax | Strict schema | Mean ms/row |
|---|---|---|---|---|---|---|---|---|
| B1 | 100.0% | 100.0% to 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 0.064 |
| B2 | 15.0% | 8.0% to 23.0% | 5.7% | 8.0% | 2.0% | 100.0% | 86.0% | 1651.640 |
| B3 | 26.0% | 16.0% to 37.0% | 15.3% | 12.0% | 3.0% | 100.0% | 100.0% | 3367.676 |

## Held-out test

200 cases across 100 families. Intervals resample complete families 1,000 times.

| Run | Accuracy | 95% interval | Macro F1 | Both right | Exact IDs | JSON syntax | Strict schema | Mean ms/row |
|---|---|---|---|---|---|---|---|---|
| B1 | 100.0% | 100.0% to 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 0.068 |
| B2 | 19.5% | 13.0% to 26.5% | 6.8% | 10.0% | 0.0% | 99.5% | 94.0% | 2393.102 |
| B3 | 23.5% | 16.5% to 31.0% | 11.7% | 13.0% | 1.5% | 100.0% | 100.0% | 2679.803 |

## Error costs and paired interventions

| Run | Missed insufficient | False alarm | Flip both right | Invariant both right | Median ms/row |
|---|---|---|---|---|---|
| B1 | 0.0% | 0.0% | 100.0% | 100.0% | 0.053 |
| B2 | 100.0% | 0.0% | 0.0% | 20.0% | 2449.762 |
| B3 | 100.0% | 5.0% | 0.0% | 26.0% | 2565.900 |

A critical miss is any failure to identify an insufficient record, including invalid output. False alarms count sufficient or out-of-scope records classified as insufficient, incomplete or conflicting. Invalid outputs count against accuracy but do not trigger that false-alarm definition.

The flip and invariant subsets each contain 50 pairs. Pair accuracy measures joint correctness. Repeating a wrong answer earns zero.

## Accuracy by challenge

| Category | Cases | B1 | B2 | B3 |
|---|---|---|---|---|
| A · Threshold | 20 | 100.0% | 45.0% | 50.0% |
| B · Applicability | 40 | 100.0% | 0.0% | 0.0% |
| C · Dates | 20 | 100.0% | 0.0% | 0.0% |
| D · Missing reading and precedence | 20 | 100.0% | 0.0% | 5.0% |
| E · Filing change | 20 | 100.0% | 0.0% | 0.0% |
| F · Conflicting limits | 40 | 100.0% | 25.0% | 40.0% |
| G · Certificate dependency | 20 | 100.0% | 0.0% | 0.0% |
| H · Still sufficient | 20 | 100.0% | 100.0% | 100.0% |

## Per-class metrics and confusion matrices

Rows give the true status. Prediction columns use S for EVIDENCE_SUFFICIENT, I for EVIDENCE_INSUFFICIENT, M for ADDITIONAL_EVIDENCE_REQUIRED, O for OUT_OF_SCOPE, C for CONFLICT_REQUIRES_REVIEW. Invalid covers every strict validation failure. Precision is zero if the class is never predicted.

### B1

| True | Precision | Recall | F1 | S | I | M | O | C | invalid |
|---|---|---|---|---|---|---|---|---|---|
| S | 100.0% | 100.0% | 100.0% | 40 | 0 | 0 | 0 | 0 | 0 |
| I | 100.0% | 100.0% | 100.0% | 0 | 40 | 0 | 0 | 0 | 0 |
| M | 100.0% | 100.0% | 100.0% | 0 | 0 | 40 | 0 | 0 | 0 |
| O | 100.0% | 100.0% | 100.0% | 0 | 0 | 0 | 40 | 0 | 0 |
| C | 100.0% | 100.0% | 100.0% | 0 | 0 | 0 | 0 | 40 | 0 |

### B2

| True | Precision | Recall | F1 | S | I | M | O | C | invalid |
|---|---|---|---|---|---|---|---|---|---|
| S | 20.7% | 97.5% | 34.2% | 39 | 0 | 0 | 0 | 0 | 1 |
| I | 0.0% | 0.0% | 0.0% | 36 | 0 | 0 | 0 | 0 | 4 |
| M | 0.0% | 0.0% | 0.0% | 38 | 0 | 0 | 0 | 0 | 2 |
| O | 0.0% | 0.0% | 0.0% | 39 | 0 | 0 | 0 | 0 | 1 |
| C | 0.0% | 0.0% | 0.0% | 36 | 0 | 0 | 0 | 0 | 4 |

### B3

| True | Precision | Recall | F1 | S | I | M | O | C | invalid |
|---|---|---|---|---|---|---|---|---|---|
| S | 22.9% | 100.0% | 37.2% | 40 | 0 | 0 | 0 | 0 | 0 |
| I | 0.0% | 0.0% | 0.0% | 37 | 0 | 0 | 0 | 3 | 0 |
| M | 0.0% | 0.0% | 0.0% | 29 | 0 | 0 | 0 | 11 | 0 |
| O | 0.0% | 0.0% | 0.0% | 36 | 0 | 0 | 0 | 4 | 0 |
| C | 28.0% | 17.5% | 21.5% | 33 | 0 | 0 | 0 | 7 | 0 |

## Reading these results

B1 solves every test case. It uses prior knowledge of the synthetic document grammar and the task rules, including which dates and readings supersede others. This is a strong alternative on these templates. Its performance under free-form documents is unknown.

Exact IDs requires the same set as the oracle, irrespective of order. Extra true citations lose this metric. A valid rationale may still contain a false statement. JSON syntax counts parseable JSON, while strict validation also checks types, allowed labels, keys, record identity and document references.

Timing divides each batch wall time by its actual size, including chat rendering, generation and decoding. B1 runs one record at a time. The neural models use greedy decoding with thinking disabled and batches of 16 on an RTX 5050 Laptop GPU. These are throughput measurements rather than interactive service times.

Raw outputs and the first three available successes, errors and invalid responses appear in the [result files](results/). The deterministic cases share decision logic with the training generator. A change over Qwen cannot by itself isolate the contribution of pairing. That would require a matched unpaired training run.
