---
name: icpgraph
description: ICP scoring and graph engine for CRM exports, transcripts, surveys, docs, and code
trigger: /icp
---

# /icp

Run the same ICP workflow used by the main skill. Outputs go to `icp-out/`.

## Pipeline

1. Install check and interpreter capture.
2. Detect CRM, transcript, survey, doc, and code files.
3. Parse CSV data deterministically.
4. Extract semantic ICP entities from transcripts and docs.
5. Build a `MultiDiGraph`.
6. Score companies.
7. Cluster segments.
8. Analyze correlations and feature fit.
9. Write `ICP_REPORT.md`, `graph.json`, and `graph.html`.

## Follow-up commands

```bash
icpgraph score <path>
icpgraph query "<question>"
icpgraph segment --graph icp-out/graph.json
```
