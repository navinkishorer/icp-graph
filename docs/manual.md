# Manual

This is the longer-form user guide for the current public version of `icpgraph`.

## Product shape

`icpgraph` is currently a graph-first toolkit:

1. Build or refresh `icp-out/graph.json`
2. Use the CLI to score, inspect, query, and explain the graph

The graph build path is available today through the Python API and internal helpers. The polished public one-command corpus-to-graph CLI is still on the roadmap.

## Supported public workflow

### Build a graph from local inputs

```python
from pathlib import Path

from icpgraph.extract import collect_files, extract
from icpgraph.build import build_from_json
from icpgraph.export import to_json

root = Path("my_customer_data")
paths = collect_files(root)
result = extract(paths, cache_root=Path("."))
graph = build_from_json(result, directed=True)
Path("icp-out").mkdir(exist_ok=True)
to_json(graph, {}, "icp-out/graph.json")
```

### Score companies

```bash
icpgraph score icp-out/graph.json
```

### Inspect segments

```bash
icpgraph segment icp-out/graph.json
```

### Query the graph

```bash
icpgraph query "Which companies show the strongest buying signals?" --graph icp-out/graph.json
icpgraph explain "Atlas Bank" --graph icp-out/graph.json
icpgraph path "Atlas Bank" "RBAC + audit trails" --graph icp-out/graph.json
```

## Input types

Customer evidence:

- CRM-style CSV
- Survey JSON
- Customer transcripts in `.txt`
- Customer notes in `.md`, `.rst`, and `.txt`

Code evidence:

- Python, JavaScript/TypeScript, Go, Rust, Java, and other tree-sitter-backed languages

## Outputs

Common outputs written to `icp-out/`:

- `graph.json`
- `graph.html`
- `GRAPH_REPORT.md`
- `ICP_REPORT.md`
- `wiki/`

## Reading score output

Company scores are composed from:

- pain
- feature
- context
- coverage

The goal is not to produce a mysterious magic score. The goal is to produce an inspectable ranking backed by evidence you can audit.

## Current limitations

- `score` does not build from raw files directly
- text extraction is heuristic and intentionally conservative
- some platform-install helper docs are broader than the core public workflow

## Best practices

- Keep source company names normalized
- Use synthetic data for demos
- Rebuild the graph after changing source files
- Verify top-ranked accounts against known outcomes
