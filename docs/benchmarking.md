# Benchmarking

This document describes the public-safe benchmarking policy for `icpgraph`.

## Principles

- Public benchmarks must be reproducible.
- Public benchmarks must not require redistributing third-party or customer data without explicit rights.
- Public benchmark claims should be backed by checked-in methodology and summary outputs.

## What belongs in the public repo

- Synthetic corpora
- Clearly redistributable examples
- Benchmark commands
- Summary metrics
- Generated `graph.json` artifacts for public-safe examples
- Written analysis of what the benchmark demonstrates

## What does not belong in the public repo

- Customer data
- Private transcripts
- Internal documents
- Downloaded third-party corpora with unclear redistribution rights
- Screenshots or reports derived from non-public source material

## Recommended benchmark layout

```text
synthetic_data/
  deterministic ICP examples with expected outcomes

worked/
  public-safe benchmark outputs and example corpora

internal/
  private evaluation assets, proprietary corpora, and non-public reports
```

## Current public examples

- `synthetic_data/known_good_baseline/` for deterministic ICP ranking checks
- `worked/httpx/` for a synthetic Python-library-style graph benchmark
- `worked/mixed-corpus/` for a small heterogeneous example
- `worked/example/` for a simple code-plus-doc graph walkthrough

## How to publish a benchmark claim

Each public benchmark should include:

1. Corpus description
2. Input file count
3. Approximate corpus size
4. Exact commands run
5. Summary metrics
6. Short explanation of what the result means
7. Limitations of the benchmark

## Launch-day recommendation

For the first public release, anchor the benchmark story around:

- deterministic synthetic ICP accuracy
- public-safe worked examples
- methodology, not inflated benchmark claims

That is more credible than publishing a bigger claim with unclear data provenance.
