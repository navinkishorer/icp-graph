---
name: icpgraph
description: ICP scoring and graph engine for CRM exports, transcripts, surveys, docs, and code
trigger: /icp
---

# /icp

Run the ICP workflow:

1. detect inputs
2. parse structured CSV sources
3. extract semantic ICP entities
4. build a `MultiDiGraph`
5. score companies
6. cluster segments
7. analyze hidden correlations
8. export report, graph JSON, and HTML

Use `icpgraph query`, `icpgraph path`, and `icpgraph explain` for follow-up questions.
