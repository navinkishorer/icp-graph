# Security Policy

`icpgraph` is intended to run locally against files you control. The project does not expose a network service in its normal workflow, and it does not execute source code during extraction.

## Supported versions

Security fixes are applied to the latest release on `main`.

| Version | Supported |
| --- | --- |
| Latest release | Yes |
| Older releases | Best effort only |

## Reporting a vulnerability

Do not open a public GitHub issue for a security report.

Use one of these channels instead:

1. GitHub private vulnerability reporting, if enabled for the repository.
2. Direct email to the maintainer listed in the repository metadata.

Please include:

- A clear description of the issue
- A minimal reproduction
- Expected impact
- Any proposed mitigation, if you have one

Target response times:

- Acknowledgement within 2 business days
- Initial triage within 5 business days
- Critical fix or mitigation plan as quickly as practical

## Security boundaries

The project is designed around a few explicit constraints:

- Graph analysis is local-first.
- The MCP interface runs over stdio, not a public network socket.
- Source files are parsed; they are not executed.
- Optional remote fetching is user-initiated, not background behavior.

## Current protections

| Area | Current behavior |
| --- | --- |
| Remote fetch safety | URL validation restricts scheme and rejects private, loopback, link-local, and metadata targets before fetching |
| Oversized downloads | Fetch helpers stream responses and stop at configured size limits |
| HTTP failures | Non-2xx responses raise errors instead of being treated as content |
| Graph path safety | Graph-loading paths are resolved and constrained to expected output locations |
| HTML output | User-controlled labels are sanitized and escaped before HTML export |
| MCP text output | Labels are sanitized before text responses are returned to clients |
| Malformed text input | File decoding uses replacement mode so bad encodings degrade instead of crashing extraction |
| Filesystem walking | Directory traversal does not follow symlinks by default |
| Corrupted graph files | JSON load failures surface a readable recovery message |

## What `icpgraph` does not do

- It does not open a long-lived HTTP server for normal usage.
- It does not execute code discovered in a repository.
- It does not require storing cloud credentials to build or score a local graph.
- It does not silently fetch remote data during normal local extraction.

## Operational guidance

- Treat imported customer data as sensitive and keep it out of git.
- Review any generated `graph.json` before sharing it externally.
- Use synthetic datasets for demos, benchmarks, and screenshots unless you have explicit redistribution rights.
