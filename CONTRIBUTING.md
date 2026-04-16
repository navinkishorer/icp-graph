# Contributing to `icpgraph`

Thanks for considering a contribution.

`icpgraph` is a local-first graph and ICP scoring toolkit. The public CLI is currently graph-first: contributors should assume `score`, `segment`, `query`, `path`, and `explain` operate on an existing `graph.json`, while corpus-to-graph assembly is still partly library-driven.

## Before you start

- Open an issue before large feature work.
- Keep scope tight. Small, reviewable pull requests land faster.
- Prefer synthetic or clearly redistributable fixtures in tests and examples.

## Development setup

```bash
git clone https://github.com/<your-user>/icp-graph.git
cd icp-graph
python -m venv .venv
source .venv/bin/activate
pip install -e ".[all]"
```

## Useful local commands

Run the test suite:

```bash
python -m pytest -q
```

Run a focused test file:

```bash
python -m pytest tests/test_extract.py -q
```

Score an existing graph:

```bash
icpgraph score icp-out/graph.json
```

Refresh the repo graph after code changes:

```bash
icpgraph update .
```

## Contribution standards

Every contribution should try to satisfy these:

- Clear user value
- Focused diff
- Tests for behavior changes
- Updated docs for public-facing changes
- No machine-specific paths, local config, or private data in committed files

## Areas that are especially useful

- Better corpus-to-graph workflows
- Better explanations and report formatting
- Additional tree-sitter language coverage
- Safer and clearer public benchmark methodology
- Documentation, examples, and onboarding polish

## Project structure

```text
icpgraph/
  __main__.py     CLI entrypoints
  detect.py       File detection and classification
  extract.py      Deterministic extraction for code and customer data
  build.py        Graph construction
  score.py        ICP scoring logic
  export.py       JSON/HTML/Cypher export helpers
  report.py       Report generation
  serve.py        MCP stdio server
  watch.py        Incremental rebuild workflow

tests/
  unit and integration coverage

synthetic_data/
  public-safe sample corpora and expected outcomes
```

## Pull request checklist

Before opening a PR, make sure you have done the following:

- Added or updated tests where behavior changed
- Updated `README.md` if the user-facing workflow changed
- Updated examples if command behavior changed
- Removed temporary outputs and local artifacts
- Confirmed any bundled sample data is safe to redistribute

## Issue reports

Bug reports should include:

- Python version
- Operating system
- Exact command run
- Error output or traceback
- Minimal reproduction

Feature requests should include:

- The workflow you are trying to enable
- Why the current behavior is insufficient
- The smallest useful change that would help

## License

By contributing, you agree that your contributions will be licensed under the repository license.
