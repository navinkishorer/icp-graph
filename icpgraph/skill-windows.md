---
name: icpgraph-windows
description: ICP scoring and graph engine for CRM exports, transcripts, surveys, docs, and code
trigger: /icp
---

# /icp

Use the Windows shell to run the ICP pipeline and write outputs to `icp-out\`.

## Sequence

1. verify `icpgraph` import
2. detect file types
3. parse CRM and survey CSVs
4. extract transcript and document semantics
5. build the graph
6. score companies
7. cluster segments
8. analyze correlations and fit
9. write `ICP_REPORT.md`, `graph.json`, and `graph.html`

## Commands

```powershell
icpgraph score .
icpgraph segment --graph icp-out/graph.json
icpgraph query "which segment has highest fit?"
```
