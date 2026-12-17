# REVALIDATE-1

**Counterfactual Evidence Revalidation in Small Language Models Under Evolving Engineering Requirements**

A fictional inspection measured 42 MPa against a former minimum of 40. A revision raises it to 45. Does the revision cover this component and inspection date? Which document controls? Would replacing the result with 48 MPa change the decision? Would changing the file tab?

REVALIDATE-1 tests whether a compact language model can distinguish those interventions. It returns one classification, an inspection record, document references, a short explanation and an advisory next step. It must never authorize work. All evidence, dates and thresholds are synthetic.

[Independent results](RESULTS.md) · [Dataset card](DATASET_CARD.md) · [Adaption experiment log](ADAPTION_USAGE.md) · [Walkthrough](notebooks/walkthrough.md)

## Experiment

RevalBench contains 100 validation cases and 200 held-out test cases. Each pair differs in one fact. Half the test pairs should change status and half should retain it. Test document templates, families and measurement names are held out. The [frozen evaluator](evidence/freeze.json) gives malformed output zero classification credit. The strongest base Qwen prompt got 47/200 cases and 13/100 pairs correct. A hand-built parser that knows this benchmark's document grammar got every case right. Its score puts any neural improvement in context.

The [1,430-row training upload](data/sft.jsonl) combines controlled pairs with reviewed Invent scenarios and verified fictional document extractions. It contains only prompts and completions. The [Visualize audit](evidence/VISUALIZE.md) motivated adding invariant pairs across all five labels. Keep the evaluation JSONL and the audit CSV out of training.

## Verify locally

Use Python 3.12 at the project root. The checks below run offline using the Python standard library, including a full rescore from saved generations.

```sh
python -m unittest discover -s tests
python -m dataset.validate
python -m reports.scorecard
```

For PDF generation and model inference, install the pinned dependencies in a virtual environment. Use the appropriate PyTorch wheel for the host. The experiment used CUDA 13.0 and bfloat16. Keep private exports and checkpoints under the ignored private directory.

```sh
python -m pip install -r requirements.txt
python -m dataset.generator pilot
python -m dataset.generator scale
python -m dataset.packets
python adaption/curate.py
python adaption/assemble.py
```

The Invent script uses the reviewed pairs when the original private export is absent. To reconcile a fresh authenticated Forge export, save it as private/forge.jsonl and run `python adaption/check_forge.py`. The public tests also verify the retained source responses without that export. SDK helpers require an environment-provided ADAPTION_API_KEY. No API credentials are needed to rescore the experiment.

## Regenerate predictions

The evaluator resumes saved rows. To rerun without overwriting results, redirect the output directory in a fresh process as below. This leaves the [freeze manifest](evidence/freeze.json) in force. Applying the same settings on other hardware can produce slightly different predictions or timings.

```sh
python -m reports.replay B1 --split test
python -m reports.replay base --split test
```

B2 and B3 share the same [pinned Qwen base](https://huggingface.co/Qwen/Qwen3.5-0.8B/tree/2fc06364715b967f1860aea9cf38778875588b17) and chat template. B3 adds five examples selected from the seed. Use the saved raw generations to inspect individual failures. No predicted JSON is repaired.

## Limits

A schema-valid output can be wrong. The experiment tests controlled synthetic records, with few document layouts, shared decision logic and strong lexical cues. It does not establish field safety or the causal effect of pairing. Engineering review is essential. See the [dataset card](DATASET_CARD.md) for the exact conventions and exclusions.
