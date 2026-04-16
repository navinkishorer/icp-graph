---
name: icpgraph
description: ICP scoring and graph engine for CRM exports, transcripts, surveys, docs, and code
trigger: /icp
---

# /icp

Run the ICP workflow on the target directory and write outputs to `icp-out/`.

## Usage

```
/icp
/icp <path>
/icp <path> --deep
/icp <path> --update
/icp <path> --tech-stack
/icp <path> --no-viz
/icp query "<question>"
/icp path "Company" "Feature"
/icp explain "PainPoint"
```

## Pipeline

1. Install check: ensure `icpgraph` imports and write `icp-out/.icpgraph_python`.
2. Detect files: summarize CRM exports, transcripts, surveys, documents, and code.
3. Extract Part A: run deterministic CSV parsing for CRM and survey data.
4. Extract Part B: run semantic extraction for transcripts and documents.
5. Build graph: merge extracted nodes and edges into a `MultiDiGraph`.
6. Score companies: run `score_all_companies()` and cache `icp-out/.icpgraph_scores.json`.
7. Cluster segments: run community detection and cohesion scoring.
8. Analyze fit: compute hidden correlations, segment scores, and feature-segment matrix.
9. Report and export: write `icp-out/ICP_REPORT.md`, `icp-out/graph.json`, and `icp-out/graph.html`.

## Extraction guidance

Use the full ICP taxonomy:

- `Company`
- `Persona`
- `PainPoint`
- `UseCase`
- `Feature`
- `Integration`
- `Competitor`
- `Industry`
- `BuyingSignal`
- `Objection`
- `Trigger`
- `Segment`

Use evidence labels rigorously:

- `EXTRACTED`
- `INFERRED`
- `AMBIGUOUS`

Prefer verbatim customer language for `PainPoint` nodes when transcripts include direct quotes.

## Expected outputs

```
icp-out/
├── graph.json
├── graph.html
├── ICP_REPORT.md
└── .icpgraph_scores.json
```

After the run, surface:

- segment heatmap summary
- top companies by ICP score
- core ICP signals
- an offer to trace the highest-scoring company through the graph
