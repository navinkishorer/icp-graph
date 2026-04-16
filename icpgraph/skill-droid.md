---
name: icpgraph
description: ICP scoring and graph engine for CRM exports, transcripts, surveys, docs, and code
trigger: /icp
---

# /icp

Run the ICP pipeline in nine steps:

1. install check
2. detect files
3. parse CRM and survey CSVs
4. extract transcript and doc semantics
5. build `MultiDiGraph`
6. score companies
7. cluster segments
8. analyze hidden correlations and fit matrix
9. write `icp-out/ICP_REPORT.md`, `icp-out/graph.json`, `icp-out/graph.html`
