# Adaption experiment log

17 December 2026, India Standard Time. The authenticated dashboard was used for live operations. The [event log](evidence/steps.json) records observations and quotes. Dataset links require the originating account. SDK helpers are optional and do not imply additional runs.

## Data preparation

| Operation | Evidence | Outcome |
|---|---|---|
| Invent | [e3ccf2f2-938a-4bda-8a9c-a0001b53fc51](https://adaptionlabs.ai/app/dataset/e3ccf2f2-938a-4bda-8a9c-a0001b53fc51) | 32 fictional cases downloaded for 4 credits |
| Forge | [cdc4beaa-e744-444f-a24a-da324ce4ed47](https://adaptionlabs.ai/app/dataset/cdc4beaa-e744-444f-a24a-da324ce4ed47) | 20 pages extracted for 20 credits |
| Adaptive Data and Expand | [5a3acc2d-d667-4f37-a62d-7ea606eeedeb](https://adaptionlabs.ai/app/dataset/5a3acc2d-d667-4f37-a62d-7ea606eeedeb) | 20 source completions plus 20 similar rows for 2 credits |
| Visualize | [Session and charts](evidence/VISUALIZE.md) | Audited all 1,200 seed rows. No additional debit visible |
| SFT adaptation | [a9b12dbf-287e-4ba6-a875-c9ec008aefd4](https://adaptionlabs.ai/app/dataset/a9b12dbf-287e-4ba6-a875-c9ec008aefd4) | 1,430 rows. Initial quality 8/10, 16.7th percentile. Quoted 15 credits and 28 minutes |

### Invent

[Request](adaption/pilot.txt) covered eight reasoning categories. The 32 proposed labels comprised 12 conflicts, ten insufficient, six sufficient, four additional evidence and zero scope exclusions. Six outputs passed the project parser. Some outputs used other keys or document ID styles. A service closet was marked sufficient despite the revised requirement being confined to high-traffic corridors. The [curation script](adaption/curate.py) records the five selected prompts, corrected decisions and counterfactual edits.

### Forge and Blueprint

The [PDF builder](dataset/packets.py) renders twenty independent fictional dossiers. Each includes an original and revised specification, notice, inspection, certificate, test and engineering clarification. No reference answer enters the document. Select per-page processing, instruction data, key_value as prompt and the other extracted fields as context, with completion generation enabled. Some pages were extracted into table instead. Both forms were verified.

The [global policy](adaption/blueprint.txt) and [JSON rules](adaption/schema.txt) require scope before compliance, no invented facts, human review for unresolved conflict and no authorization. Checklist verification was enabled. Prompt deduplication, House Special, web grounding and reasoning traces were off. The final SFT job used the concise length control with prompt and completion mapped directly.

### Expansion and reconciliation

The small document pilot includes threshold, exception, effective-date, gap, control, conflict and dependency cases. Expand added twenty similar examples, zero related and zero other. The job launched around 13:54 with an 11-minute estimate. Success was observed by 14:29. The platform rated the data 4.0 before and 9.4 after, a quality measure separate from model accuracy.

Of 20 source outputs, 12 passed the strict parser and ten of these had correct labels. Three also matched the canonical reference set. Including eight fenced outputs solely for diagnosis gave 16 agreeing labels. Pages 1 and 19 were sufficient under controlling limits. Pages 6 and 20 lacked required evidence. See [original generated responses](evidence/forge_output.jsonl) and [checks](evidence/forge_audit.json).

The PDF-derived targets were uploaded while processing finished. Afterwards, all 140 extracted records matched the sources, and merging the reconciled examples reproduced the same SHA-256 as the uploaded file. Eleven of the twenty expanded answers passed structural checks. These new scenarios lacked independent labels. One weld example stipulated a non-load-bearing assumption but the answer disputed that assumption. All twenty were kept outside training. No translation run was launched.

### Visualize

The [downloaded charts and questions](evidence/VISUALIZE.md) document the class counts, missing evidence and lexical correlations. Retain the similar pairs, eliminate exact prompt duplicates and broaden filing-only controls across all statuses. The resulting [training manifest](evidence/training.json) contains 715 families.

## Independent measurements

[RevalBench](RESULTS.md) uses a separate frozen test, with raw generations and family bootstrap intervals. The visible-text parser scored 100%, zero-shot Qwen 19.5% and few-shot Qwen 23.5% on test. The baselines finished before any model training.
