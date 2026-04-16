# Architecture

`icpgraph` is a Python package and CLI for ICP scoring over a heterogeneous evidence graph. The graph is built as a `networkx.MultiDiGraph` so multiple typed relations between the same pair of nodes are preserved.

## Pipeline

```
detect() -> extract() -> build_from_json() -> score_all_companies()
         -> cluster() -> analyze() -> report.generate() -> export()
```

All pipeline stages communicate through plain dict payloads and NetworkX graphs. Persistent outputs are written under `icp-out/`.

## Modules

| Module | Responsibility |
| --- | --- |
| `icpgraph.detect` | Classify files and summarize corpus composition |
| `icpgraph.extract` | AST extraction, semantic extraction scaffolding, CRM CSV parsing |
| `icpgraph.validate` | Enforce extraction schema including ICP-specific node and edge types |
| `icpgraph.build` | Build `MultiGraph` / `MultiDiGraph` objects from extraction JSON |
| `icpgraph.score` | Compute company and segment ICP scores |
| `icpgraph.cluster` | Community detection and cohesion scoring |
| `icpgraph.analyze` | Anchor nodes, hidden correlations, and ICP questions |
| `icpgraph.report` | Legacy report rendering plus ICP report generation |
| `icpgraph.export` | HTML, JSON, SVG, GraphML, Neo4j, wiki, and related exports |
| `icpgraph.serve` | MCP-compatible graph query server with ICP tools |
| `icpgraph.__main__` | CLI entrypoints, install helpers, and command orchestration |

## Data model

### Legacy node types

- `code`
- `document`
- `paper`
- `image`
- `rationale`

### ICP node types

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

### ICP relation examples

- `has_pain_point`
- `requires_feature`
- `validates_fit`
- `correlates_with`
- `influences_buy`
- `blocks_adoption`
- `triggers_evaluation`
- `part_of_integration`

Each ICP node may carry `icp_weight` and `evidence_count`.

## Scoring

`icpgraph.score` computes four bounded sub-scores per company:

- `pain_score`
- `feature_score`
- `context_score`
- `coverage_score`

The default composite weights are:

- `pain`: `0.35`
- `feature`: `0.30`
- `context`: `0.20`
- `coverage`: `0.15`

Confidence weights are applied from edge evidence labels:

- `EXTRACTED`: `1.0`
- `INFERRED`: `0.7`
- `AMBIGUOUS`: `0.3`

## Reporting

`icpgraph.report.generate()` supports two modes:

- legacy graph report rendering for old callers
- ICP report rendering when `company_scores` are provided

The ICP report writes `icp-out/ICP_REPORT.md` and includes score summaries, segment views, feature matrices, hidden correlations, and surfaced ICP questions.

## MCP

`icpgraph.serve` exposes:

- `search`
- `query`
- `path`
- `explain`
- `score_company`
- `segment_heatmap`

Default graph path is `icp-out/graph.json`.
