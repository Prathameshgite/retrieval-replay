# Retrieval Replay

Did a new search index improve document retrieval while making a particular question harder to answer? Compare two sets of ranked results before changing a retrieval-augmented generation (RAG) pipeline.

## Run the synthetic example

From this folder with Python 3.10+ run the following. No dependencies or API keys are required.

```sh
python -m unittest
python replay.py demo.jsonl -k 2
```

```text
Recall@2: 0.500 -> 1.000
MRR@2: 0.500 -> 0.833
Review: ["shipping"]
```

Both averages improve. For shipping, the useful document slipped from first to second. Its reciprocal rank fell from 1 to 0.5 even though both rankings found the document.

## Compare your own runs

Use one JSON object per line as in [demo.jsonl](demo.jsonl). Supply a unique query ID in `id`, a nonempty list of judged document IDs in `relevant`, and ranked ID lists in `before` and `after`. IDs are case-sensitive strings. An empty ranking counts as a miss. Use anonymous IDs because the report prints query IDs.

- Recall is the fraction of distinct relevant IDs found in the first k slots.
- Reciprocal rank is one divided by the first relevant position, or zero for a miss. MRR is its mean across queries.
- Each query has equal weight. Duplicate hits consume slots without adding recall. Review lists every query where either measure decreased.

The default k is 5. Add `--fail-on-drop` to exit with code 1 for any regression in CI. Invalid input exits with code 2. Successful checks exit with code 0.

## Limits

The tool evaluates stored rankings only. It treats unjudged documents as irrelevant and assumes both indexes share stable document IDs. It cannot measure generated answer quality or determine statistical significance.
