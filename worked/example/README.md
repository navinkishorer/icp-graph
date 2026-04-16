# Reproducible Example

A small document pipeline — parser, validator, processor, storage, API — with architecture notes and research notes. Seven files, two languages, clear call relationships between modules.

Run icpgraph on it and you get a knowledge graph showing how the modules connect, which functions call which, and how the architecture notes relate to the code.

## Input files

```
raw/
├── parser.py        — reads files, detects format, kicks off the pipeline
├── validator.py     — schema checks, calls processor for text normalization
├── processor.py     — keyword extraction, cross-reference detection
├── storage.py       — persists everything, maintains the index
├── api.py           — HTTP handlers that orchestrate the above four modules
├── architecture.md  — design decisions and module responsibilities
└── notes.md         — open questions and tradeoffs
```

## How to run

Build a graph from the bundled raw corpus:

```bash
python - <<'PY'
from pathlib import Path
from icpgraph.extract import collect_files, extract
from icpgraph.build import build_from_json
from icpgraph.export import to_json

root = Path("worked/example/raw")
paths = collect_files(root)
result = extract(paths, cache_root=Path("."))
graph = build_from_json(result, directed=True)
Path("icp-out").mkdir(exist_ok=True)
to_json(graph, {}, "worked/example/graph.json")
PY
```

Then inspect the result with the CLI:

```bash
icpgraph explain "storage.py" --graph worked/example/graph.json
icpgraph path "api.py" "storage.py" --graph worked/example/graph.json
icpgraph benchmark worked/example/graph.json
```

No PDF or image extraction is required for this example.

## What to expect

- `api.py` as a hub node connected to all four modules
- `storage.py` as the highest-degree god node (everything reads and writes through it)
- `parser.py` calling `validator.py` and `storage.py`
- `architecture.md` and `notes.md` linked to the code modules they discuss
- 2 communities: the four Python modules together, the two markdown files together (or api.py in its own cluster given high connectivity)

## After it runs

Ask questions from your AI coding assistant:

- "what calls storage directly?"
- "what is the shortest path between parser and processor?"
- "which module has the most connections?"
- "what does the architecture doc say about the storage design?"

The graph artifact for this example lives in `worked/example/graph.json`.
