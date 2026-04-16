# icpgraph

`icpgraph` turns CRM exports, customer transcripts, surveys, product docs, and code into an ICP scoring graph. It keeps the reusable graph plumbing from `graphify`, but the default workflow is now company fit analysis instead of generic concept mapping.

## What it produces

```
icp-out/
├── graph.json                  # persisted MultiDiGraph
├── graph.html                  # interactive graph view
├── ICP_REPORT.md               # segment and company fit report
├── .icpgraph_scores.json       # cached company scores
└── cache/                      # extraction cache
```

## Core workflow

1. Detect CRM, transcript, survey, document, and code files.
2. Extract deterministic structure from CSV and AST sources.
3. Extract semantic ICP entities from transcripts and docs.
4. Build a `networkx.MultiDiGraph`.
5. Score companies with `score.py`.
6. Cluster segments and compute segment-level fit.
7. Export HTML, JSON, report, and MCP query surfaces.

## ICP model

Supported ICP node types:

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
- plus legacy corpus nodes such as `code`, `document`, `paper`, `image`, `rationale`

Every ICP node supports:

- `icp_weight: float`
- `evidence_count: int`

## Install

```bash
pip install .
```

The primary CLI is:

```bash
icpgraph --help
```

## CLI

```bash
icpgraph score <path>
icpgraph score --graph icp-out/graph.json
icpgraph segment --graph icp-out/graph.json
icpgraph query "which segment has the strongest fit?"
icpgraph path "Acme Corp" "Multi-tenant API"
icpgraph explain "Enterprise IT"
```

## MCP server

```bash
python -m icpgraph.serve icp-out/graph.json
```

The MCP surface includes the legacy graph navigation tools plus ICP-specific tools:

- `score_company`
- `segment_heatmap`

## Skill trigger

The ICP workflow is exposed as `/icp` in the packaged skill files under `icpgraph/skill*.md`.

## Status

This repository is mid-migration from `graphify` to `icpgraph`.

- The new implementation lives in `icpgraph/`.
- Some legacy compatibility code and tests still reference `graphify/`.
- The intended output root is `icp-out/`.

## Development

Run focused tests while migrating:

```bash
python -m pytest tests/test_icp_validate.py tests/test_score.py
python -m pytest tests/test_icp_detect.py tests/test_icp_extract.py
python -m pytest tests/test_icp_analyze_report.py tests/test_icp_serve.py
```
