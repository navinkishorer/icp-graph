---
name: icpgraph
description: ICP scoring and graph engine for CRM exports, transcripts, surveys, docs, and code
trigger: /icp
---

# /icp

Build the ICP graph in `icp-out/` and use the cached outputs for follow-up answers.

## Sequence

1. Detect files.
2. Parse CRM and survey CSVs.
3. Extract transcript and document semantics.
4. Build the `MultiDiGraph`.
5. Score companies and segments.
6. Write `icp-out/ICP_REPORT.md`.
7. Export HTML and JSON.
