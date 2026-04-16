---
name: icpgraph
description: ICP scoring and graph engine for CRM exports, transcripts, surveys, docs, and code
trigger: /icp
---

# /icp

Primary workflow:

1. detect
2. deterministic CSV extraction
3. semantic transcript and doc extraction
4. build graph
5. score companies
6. cluster segments
7. analyze fit
8. export `icp-out/`

End the run by summarizing:

- best-fit segment
- highest-scoring companies
- strongest pain points
- highest-value follow-up questions
