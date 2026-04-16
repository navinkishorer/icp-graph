# icpgraph

[![CI](https://github.com/navinkishorer/icp-graph/actions/workflows/ci.yml/badge.svg)](https://github.com/navinkishorer/icp-graph/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

`icpgraph` is a graph-first ICP scoring toolkit for customer evidence and codebase context.

Today, the stable public workflow is:

1. build or update a graph under `icp-out/graph.json`
2. use the CLI to score companies, inspect segments, query the graph, and export results

It is designed for founders, GTM teams, and developer-tooling teams who want a transparent, inspectable scoring layer instead of a black-box spreadsheet or prompt.

## Why it matters

- It gives you a structured graph of companies, pains, features, triggers, objections, and segments.
- It makes scoring auditable. You can inspect the signals behind a score instead of trusting a hidden model.
- It supports graph-based exploration after extraction: ranking, segment views, path tracing, explanation, and report generation.
- It works locally and keeps sensitive customer context on your machine unless you explicitly fetch remote content with `ingest`.

## What icpgraph does now

Publicly shipped and usable today:

- deterministic extraction for CRM-style CSVs
- deterministic extraction for survey JSON, customer transcripts, and customer-style markdown notes
- code graph extraction for supported languages using tree-sitter
- graph build and export through the Python modules
- CLI tools for scoring, segment analysis, querying, path finding, explanation, watch/update, and benchmark reporting
- local MCP server over stdio for graph-powered assistant workflows

## What it does not do yet

- It does **not** currently provide a single public CLI command that takes a raw corpus path and performs the full end-to-end build pipeline in one step.
- The `score` CLI command reads an existing `graph.json`; it does not build one from raw files.
- Transcript and markdown extraction are intentionally conservative and heuristic-based.
- Some richer workflows described in older internal skill docs are not yet packaged as a polished public CLI flow.

## Install

Standard install:

```bash
pip install .
```

With all optional extras:

```bash
pip install ".[all]"
```

Useful extras:

- `.[mcp]` for the MCP server
- `.[watch]` for filesystem watching
- `.[neo4j]` for Neo4j export
- `.[video]` for audio/video transcription

## Quick start

### 1. Build a graph from a local corpus with the Python API

If you have a folder of supported files, you can build a graph like this today:

```python
from pathlib import Path

from icpgraph.extract import collect_files, extract
from icpgraph.build import build_from_json
from icpgraph.export import to_json

root = Path("my_customer_data")
paths = collect_files(root)
result = extract(paths, cache_root=Path("."))
graph = build_from_json(result, directed=True)
to_json(graph, {}, "icp-out/graph.json")
```

If you already have `icp-out/graph.json`, skip straight to the CLI below.

### 2. Score companies from an existing graph

```bash
icpgraph score icp-out/graph.json
```

Example output:

```text
Rank  Company               ICP   Pain  Feat  Ctx   Cov   Deal
1     Atlas Bank            0.83  0.51  1.00  1.00  1.00  won
2     Northstar Health      0.83  0.51  1.00  1.00  1.00  won
3     Velocity Commerce     0.66  0.34  0.80  1.00  0.67  won
4     TinyTeam Ops          0.33  0.17  0.30  0.65  0.33  lost
```

### 3. Inspect segment performance

```bash
icpgraph segment icp-out/graph.json
```

### 4. Query and explain graph structure

```bash
icpgraph query "Which segment has the strongest product-market fit?" --graph icp-out/graph.json
icpgraph explain "Mid-market SaaS" --graph icp-out/graph.json
icpgraph path "Atlas Bank" "RBAC + audit trails" --graph icp-out/graph.json
```

### 5. Keep code graphs fresh

```bash
icpgraph update .
icpgraph watch .
```

## CLI commands

The public CLI currently supports:

| Command | Purpose |
| --- | --- |
| `icpgraph score [path]` | Score companies from `icp-out/graph.json` or another graph JSON file |
| `icpgraph segment [path]` | Print segment-level scoring summaries from a graph JSON file |
| `icpgraph query "..."` | Traverse the graph and render a text answer from a bounded subgraph |
| `icpgraph path "A" "B"` | Find a shortest path between two nodes |
| `icpgraph explain "X"` | Explain a node and its neighbors |
| `icpgraph add <url>` | Ingest a remote URL into a local corpus folder |
| `icpgraph update <path>` | Re-extract code files and refresh the local graph |
| `icpgraph watch <path>` | Watch a path and rebuild on code changes |
| `icpgraph cluster-only <path>` | Re-cluster an existing graph and regenerate reports |
| `icpgraph benchmark [graph.json]` | Measure graph-query token savings versus naive full-context reads |
| `python -m icpgraph.serve icp-out/graph.json` | Run the MCP server over stdio |

## Supported inputs

### Structured customer data

- CRM-style CSV files
- survey JSON files
- customer lists and firmographic exports

### Text evidence

- customer transcripts in `.txt`
- customer-style notes in `.md`, `.rst`, and `.txt`
- PDFs, Office documents, and optional richer ingestion paths through helper modules

### Code

- Python
- JavaScript / TypeScript
- Go
- Rust
- Java
- C / C++
- Ruby
- PHP
- Kotlin
- Scala
- Swift
- Lua
- Zig
- PowerShell
- Elixir
- Objective-C
- Julia
- Verilog

## Example output artifacts

Common outputs under `icp-out/`:

```text
icp-out/
├── graph.json
├── graph.html
├── GRAPH_REPORT.md
├── ICP_REPORT.md
├── cache/
└── wiki/
```

Typical use:

- `graph.json` for downstream tools and CLI commands
- `graph.html` for visual inspection
- `ICP_REPORT.md` for company and segment summaries
- `wiki/` for navigable graph-backed notes

## Current limitations

- The public CLI is graph-first, not corpus-first. The graph build step exists in the library, but not yet as a single polished public command.
- Some older docs still refer to assistant-skill workflows that are broader than the current public CLI.
- Text extraction from transcripts and markdown is heuristic-based and conservative by design.
- Optional extras like transcription, Neo4j export, and office-file support require extra dependencies.

## Roadmap

Near-term roadmap:

- add a first-class `build` CLI command for raw corpora
- improve public docs around corpus-to-graph workflows
- strengthen transcript/doc extraction with clearer confidence signals
- publish benchmark methodology with cleaner public-safe datasets
- add CI, release automation, and issue templates for public contributors

## Docs

- [Architecture](docs/architecture.md)
- [Benchmarking](docs/benchmarking.md)
- [Platform installs](docs/platform-installs.md)
- [Manual](docs/manual.md)
- [Live test guide](LIVE_TEST_GUIDE.md)

## Security

`icpgraph` is designed as a local tool. It does not expose a network listener during normal graph analysis, and it does not execute source files during extraction.

For vulnerability disclosure, see [SECURITY.md](SECURITY.md).

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for setup, coding standards, and release hygiene.

## License

MIT. See [LICENSE](LICENSE).
