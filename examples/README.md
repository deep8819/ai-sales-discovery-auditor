# Worked example (fictional)

Everything here is invented, for illustration only.

1. [`sample_pic.md`](sample_pic.md): what the seller **believes** the customer agreed to (Phase 1).
2. [`sample_transcript.txt`](sample_transcript.txt): what was **actually said** on the call.
3. [`sample_evaluation.json`](sample_evaluation.json): Pramāṇa's audit, which is what the report screen renders.
4. [`starter_evaluator_prompt.txt`](starter_evaluator_prompt.txt): a simplified, public version of the evaluator prompt with the same JSON contract.

## What the audit caught

| Seller believed | Customer actually said | Verdict |
|---|---|---|
| Forecasts are inaccurate | "Committed 42 crore and landed 36… second miss in a row" | ✓ Confirmed |
| Root causes: stale CRM stages, manual Friday roll-up | Customer described both | ✓ Confirmed |
| Hiring freeze caused by bad forecast | "I wouldn't say it's only because of the forecast" | △ Hypothesis |
| Value of fixing it | "I'd have to think about it" | △ Hypothesis |
| Managers waste time on reporting | "Some of them, maybe. I haven't really looked at that" | △ Hypothesis, entirely the seller's idea |

**Verdict: DO NOT ADVANCE.** The problem is real, but the customer hasn't put a value on solving it,
and the second problem is the seller's own idea. Without Pramāṇa, this deal would likely have gone
to a demo and proposal anyway. With it, the rep goes into the next call with five targeted questions
and a request to meet the CFO.
