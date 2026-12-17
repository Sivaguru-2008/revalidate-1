# Adaption Visualize audit

Analyzed the 1,200-row seed on 17 December 2026. [Open the authenticated session](https://adaptionlabs.ai/app/chat/visualize/3c247e85-87bc-4742-98f8-86d4c82a7d19). Both PNGs here are direct downloads from Visualize. The audit CSV includes extra columns for grouping only. It must never be used as the SFT file.

## Questions sent

> Chart counts for each of the five status labels and a category by status heatmap. Which categories are underrepresented? Count rows with missing_test OR required_lot_gap. Show examples by family. Flag exact duplicate prompts separately from similar pairs. Which prompt keywords correlate strongly with a label? Identify any invalid completion JSON, citations missing from the prompt, work authorization or other Blueprint violations. Are there multilingual variants to compare? Show underlying rows for anomalies and state which checks are not feasible.

![Downloaded status and category charts](visualize.png)

> Show typical irrelevant edit rows with insufficient evidence

The drill-down covered 120 rows in 60 families. The source rows for IR-11302 show 23 kN against a 27 kN minimum, both with the sand and linen filing tabs. IR-20170 gives 50 mm against a 52 mm minimum for the same tab change. IR-24177 gives 55 mm against a 51 mm maximum. All three correctly stay insufficient.

> Across all 1200 prompts, chart the label mix for the keywords unrecorded, mandatory, optional, equal rank, clarification controls, revision controls, mint and slate. Check evidence_references against prompt IDs and report unsupported references.

![Downloaded keyword chart](keywords.png)

## Findings and decisions

* Each label has 240 cases. Conflict and scope have 240 cases each. Each of the six other categories has 120. The irrelevant-edit subgroup had only insufficient outcomes. We added 100 new filing-change pairs, 20 per status, with distinct sites and new record IDs. This reduces but does not eliminate correlations. These additions are outside the charts.
* Of 476 rows with missing observations or required certificate gaps, 304 lack a reading and 172 lack a matching required certificate. Scope or authority can override either gap. Only 240 have the additional-evidence label.
* Visualize flagged 600 similar pairs, no exact prompt duplicates and 240 identical-completion pairs. An unchanged completion on an irrelevant edit is expected. Keep pairs together and disable automatic near-duplicate removal.
* Of 534 prompts mentioning equal rank, 240 are conflicts. The word unrecorded occurs in 124 conflicts, 120 evidence gaps and 60 scope exclusions. New controls vary the wording of priority and missing readings.
* No unsupported evidence IDs, invalid completion JSON or explicit work authorizations were flagged on the seed. This limited structural audit cannot certify a rationale's meaning. All examples were English. No translation equivalence claim is supported.
* Visualize counts refer to the training seed, independently checked in the CSV. None are model scores.
