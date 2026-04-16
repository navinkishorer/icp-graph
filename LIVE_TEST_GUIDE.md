# Live Test Guide

This guide is for a realistic local evaluation of `icpgraph` using the public workflow.

Important: the public CLI is currently graph-first. `icpgraph score` expects an existing `graph.json`; it does not build a graph from a raw corpus path by itself.

## Fastest public-safe test

Start with the included synthetic corpus and deterministic smoke test:

```bash
python -m pytest test_icp_synthetic.py -q
icpgraph score synthetic_data/known_good_baseline/graph.json
```

What to look for:

- Known good accounts rank above low-fit accounts
- The score breakdown is readable
- The output is stable across runs

## Build a graph from your own local corpus

Supported public inputs include:

- CRM-style CSV files
- Survey JSON files
- Customer transcripts in `.txt`
- Customer-style notes in `.md`, `.rst`, and `.txt`

Example:

```bash
python - <<'PY'
from pathlib import Path
from icpgraph.extract import collect_files, extract
from icpgraph.build import build_from_json
from icpgraph.export import to_json

root = Path("my_icp_test")
paths = collect_files(root)
result = extract(paths, cache_root=Path("."))
graph = build_from_json(result, directed=True)
Path("icp-out").mkdir(exist_ok=True)
to_json(graph, {}, "icp-out/graph.json")
PY
```

## Score and inspect the graph

```bash
icpgraph score icp-out/graph.json
icpgraph segment icp-out/graph.json
icpgraph explain "Atlas Bank" --graph icp-out/graph.json
icpgraph path "Atlas Bank" "RBAC + audit trails" --graph icp-out/graph.json
```

## What to validate

When testing with real or synthetic data, check:

- The top-ranked companies match your known good accounts
- Lost deals rank below clearly qualified wins
- Pain points map to the right feature nodes
- Segment summaries match your intuition about target markets
- Query and path outputs are readable and auditable

## Public-safe testing rules

- Prefer synthetic datasets for demos and screenshots
- Do not commit customer data, call transcripts, or internal documents
- Share benchmark methodology and summary metrics, not raw proprietary source material

## Troubleshooting

If scores look wrong:

- Check company names for duplicates or inconsistent spelling
- Confirm that pains and requested features are present in the source files
- Rebuild the graph after source edits before re-running `score`

If the graph is too sparse:

- Add more customer evidence
- Include clearer pain, feature, and outcome language
- Use the `explain` and `path` commands to confirm whether the missing links are absent from extraction or just weak in scoring
