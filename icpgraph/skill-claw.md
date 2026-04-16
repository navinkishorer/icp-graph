---
name: icpgraph
description: ICP scoring and graph engine for CRM exports, transcripts, surveys, docs, and code
trigger: /icp
---

# /icp

Use the `icpgraph` workflow, not the legacy `graphify` flow.

## Pipeline

1. Verify install.
2. Detect corpus composition.
3. Parse CRM and survey CSV files.
4. Extract ICP entities from transcripts and docs.
5. Build the `MultiDiGraph`.
6. Score companies and cache scores.
7. Cluster into segments.
8. Analyze hidden correlations and segment fit.
9. Export `icp-out/ICP_REPORT.md`, `icp-out/graph.json`, and `icp-out/graph.html`.
