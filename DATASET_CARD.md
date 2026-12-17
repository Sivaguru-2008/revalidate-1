# RevalBench and the REVALIDATE-1 training corpus

English, synthetic, single-turn instruction data. The numbers describe fictional contracts. No record represents a real site, supplier, standard or approval. Qualified personnel retain all responsibility for any engineering decision.

## Files and provenance

| File under data/ | Rows | Paired families | Use |
|---|---:|---:|---|
| train.jsonl | 1,200 | 600 | Balanced seed and B3 demonstrations |
| combined.jsonl | 1,410 | 705 | Seed plus 200 Visualize-driven controls and 10 reviewed Invent examples |
| sft.jsonl | 1,430 | 715 | Final upload, including 20 source-reconciled Forge records |
| validation.jsonl | 100 | 50 | Local pre-freeze evaluation |
| test.jsonl | 200 | 100 | Frozen local comparison |

The three training files overlap by construction. Use **only sft.jsonl** for training. It contains just prompt and completion strings. Parse the latter once to obtain the answer object. The evaluation files additionally contain family, category, facts and answer. Pass only prompt into the model. Keep both members of a family together if making new splits. The platform controls any internal split and cannot be assumed to keep families together.

The [training manifest](evidence/training.json) binds the uploaded file to its SHA-256 digest. Inventory by target is 287 sufficient, 288 insufficient, 285 requiring additional evidence, 286 out of scope and 284 conflicts. Each evaluation split is balanced across all five labels.

## Label policy

1. Check item, location and the inclusive effective date. A known exclusion takes priority over missing readings or conflicting limits.
2. If equal authorities prescribe different exact limits and no tie-break exists, refer the conflict for human review. With specified precedence, use the controlling limit.
3. A missing required lot match, missing test or dimensionally incompatible reading requires additional evidence. Gaps are distinct from a documented failing measurement.
4. Normalize compatible units using decimal arithmetic. Passing an inclusive minimum or maximum, including equality, is sufficient. Prior approval has no independent force.

These are benchmark conventions for the synthetic sources. The five Invent families instead use their explicit applicability and precedence clauses. For example, the IR-303 pour needs a date before revised strength can be evaluated. IR-7731 is outside the high-traffic corridor scope.

## Construction and quality checks

* [Counterfactual design](dataset/counterfactuals.py) defines paired interventions. The [oracle](dataset/oracle.py) receives facts only. It never receives the intended outcome, category or prompt text. The generator verifies intended transitions independently of rendering.
* The held-out cases use different identifiers, metric names and templates. Some include withdrawn measurements or administrative dates. Each ten-family block has five label changes and five invariances. Each pair changes one structured fact. Different file layouts may render that fact in several places.
* [Visualize](evidence/VISUALIZE.md) revealed that the seed's filing-only edits were all insufficient. An additional 100 pairs vary the filing tab across all five decisions. They reuse training logic, with new identifiers and locations. Every training prompt is distinct.
* Five [Invent seed scenarios](data/invent_reviewed.jsonl) were independently relabeled, paired and checked against the fictional source statements. They contribute ten rows. The untouched 32-row output is excluded.
* The [20 PDF pages](dataset/synthetic_documents/forge.pdf) each carry seven documents. The same record ID on two pages represents alternate worlds. [Reconciliation](adaption/check_forge.py) matched every body and identifier in the downloaded table or key-value extraction. The verified merge regenerated the exact uploaded bytes. Only confirmed labels and canonical evidence, rationale and follow-up survive. See the [row audit](evidence/forge_audit.json). Unverified expanded scenarios are excluded.
* The [freeze manifest](evidence/freeze.json) pins the independent comparison. The seed, generator, oracle, evaluation files, prompts and scoring logic are immutable for this experiment. Data preparation used no evaluation examples as input.

## Scope and limitations

This is a controlled test of decision logic under paraphrase. It shares a fact grammar with much of the training corpus. Lexical cues, restricted dates, document order variants, common ID suffixes and fixed category transitions create shortcuts. A deterministic parser can solve the test. The perfect parser score limits claims of generalization. The category labels describe interventions, not mutually exclusive reasoning skills.

String checks catch many citation failures but cannot establish all implications or catch every invented fact. English only. Hindi and Tamil preservation was not evaluated. No site deployment, independent professional review or causal comparison against an unpaired training corpus has been performed. Public release supports research review. No commercial rights to platform-derived material are asserted here.
