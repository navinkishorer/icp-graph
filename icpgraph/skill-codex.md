---
name: icpgraph
description: ICP scoring and graph engine for CRM exports, transcripts, surveys, docs, and code
trigger: /icp
---

# /icp

Use `icpgraph` as the primary workflow. Build the graph under `icp-out/`, then answer follow-up questions from `icp-out/graph.json` and `icp-out/ICP_REPORT.md`.

## Required pipeline

1. Ensure `icpgraph` is installed and write `icp-out/.icpgraph_python`.
2. Detect file mix with `icpgraph.detect`.
3. Parse CRM and survey CSVs deterministically.
4. Run semantic extraction over transcripts and documents.
5. Build the `MultiDiGraph`.
6. Score all companies and cache `icp-out/.icpgraph_scores.json`.
7. Cluster the graph into segments.
8. Compute hidden correlations, segment scores, and feature matrix.
9. Write `icp-out/ICP_REPORT.md`, `icp-out/graph.json`, and `icp-out/graph.html`.

## Commands

```bash
icpgraph score <path>
icpgraph query "<question>"
icpgraph segment --graph icp-out/graph.json
icpgraph path "Company" "Feature"
icpgraph explain "PainPoint"
```

## ICP extraction rules

- Use the ICP node taxonomy in `icpgraph.validate`.
- Attach `icp_weight` and `evidence_count` where available.
- Prefer customer quotes for `PainPoint` descriptions.
- Mark uncertain links as `AMBIGUOUS`.
