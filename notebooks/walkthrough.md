# RevalBench walkthrough

1. Read the two rows with family IR-24025 in the audit CSV. Each records 6.6 cm of cover. The revision requires at least 70 mm, and the certificate matches. Converting to 66 mm shows a 4 mm shortfall. Changing the filing tab alone must leave the answer unchanged.
2. Compare the IR-771 examples in data/invent_reviewed.jsonl. The June test is inside the revised period. Changing only the coefficient from 0.62 to 0.58 crosses the 0.60 minimum. Compare the cited FT-112 and both classifications.
3. Open evidence/VISUALIZE.md to see why more controls were added. Category and family are excluded from the training columns.
4. Review the raw generations in results and the INVALID column in each confusion matrix. A plausible label inside broken JSON earns no credit. Compare macro F1, both members of each pair and the exact document sets separately.
5. A qualified engineer must review every real decision. All thresholds and records here are fictional.
