# httpx Corpus Benchmark

A synthetic 6-file Python codebase modeled after httpx's architecture. Tests icpgraph on a realistic library with clean layering: exceptions → models → auth/transport → client.

## Corpus (6 files)

```
raw/
├── exceptions.py   — HTTPError hierarchy
├── models.py       — URL, Headers, Cookies, Request, Response
├── auth.py         — BasicAuth, BearerAuth, DigestAuth, NetRCAuth
├── utils.py        — header normalization, query params, content-type parsing
├── transport.py    — ConnectionPool, HTTPTransport, AsyncHTTPTransport, MockTransport
└── client.py       — Timeout, Limits, BaseClient, Client, AsyncClient
```

## How to run

Build a graph from the bundled synthetic corpus:

```bash
python - <<'PY'
from pathlib import Path
from icpgraph.extract import collect_files, extract
from icpgraph.build import build_from_json
from icpgraph.export import to_json

root = Path("worked/httpx/raw")
paths = collect_files(root)
result = extract(paths, cache_root=Path("."))
graph = build_from_json(result, directed=True)
Path("icp-out").mkdir(exist_ok=True)
to_json(graph, {}, "worked/httpx/graph.json")
PY
```

Then run:

```bash
icpgraph benchmark worked/httpx/graph.json
icpgraph explain "Client" --graph worked/httpx/graph.json
```

## What to expect

- 144 nodes, 330 edges, 6 communities
- God nodes: `Client`, `AsyncClient`, `Response`, `Request`, `BaseClient`, `HTTPTransport`
- Surprising connection: `DigestAuth` linked to `Response` — auth.py reads Response to parse WWW-Authenticate headers
- Token reduction: ~1x — 6 files fits in a context window, so there is no compression win here

The graph value on a small corpus is structural, not just compressive: you can see the dependency graph, identify hubs, and understand architecture at a glance.

Run `icpgraph benchmark worked/httpx/graph.json` to verify the numbers. Actual output is in this folder: `GRAPH_REPORT.md` and `graph.json`. Full eval: `review.md`.
