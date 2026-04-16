---
name: icpgraph
description: ICP scoring and graph engine for CRM exports, transcripts, surveys, docs, and code
trigger: /icp
---

# /icp

Use `icpgraph` and write results to `icp-out/`.

## Required outputs

- `icp-out/graph.json`
- `icp-out/graph.html`
- `icp-out/ICP_REPORT.md`
- `icp-out/.icpgraph_scores.json`

## Required analysis

- top companies by ICP score
- segment heatmap
- feature-segment fit matrix
- hidden correlations
- surfaced ICP questions
