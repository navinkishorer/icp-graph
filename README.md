# icpgraph 📊

**Turn your customer data into an ICP scoring engine.**

icpgraph analyzes CRM exports, customer transcripts, sales surveys, product documentation, and codebase patterns to build an interactive knowledge graph that scores companies and segments by fit with your ideal customer profile (ICP).

## Why icpgraph?

- **Unified analysis**: Combine structured data (CRM, CSVs) with unstructured content (transcripts, docs)
- **Automatic ICP extraction**: Identify personas, pain points, use cases, and buying signals without manual tagging
- **Interactive exploration**: Visual graph and natural language queries to understand your customer base
- **Integration-ready**: Export to Neo4j, Obsidian, or Claude Code for downstream workflows

## Quick Start

### 1. Install

```bash
pip install .
```

### 2. Analyze your data

```bash
# Scan a directory for CRM exports, documents, and code
icpgraph score ~/my-customer-data

# Or analyze a specific file
icpgraph score customers.csv
```

### 3. Explore results

Results are saved to `icp-out/`:

```
icp-out/
├── graph.json                  # Full knowledge graph
├── graph.html                  # Interactive visualization
├── ICP_REPORT.md               # Company & segment analysis
├── .icpgraph_scores.json       # Cached scores
└── wiki/                       # Navigable knowledge articles
```

Open `graph.html` in your browser to explore the graph visually. Read `ICP_REPORT.md` for scores and insights.

## Common Use Cases

### 📋 Score new customers
```bash
icpgraph score --graph icp-out/graph.json < new_customer.txt
```

### 🎯 Find similar companies
```bash
icpgraph path "Acme Corp" "BigCorp Inc" --graph icp-out/graph.json
```

### 💡 Ask questions
```bash
icpgraph query "Which segment has the strongest product-market fit?" --graph icp-out/graph.json
```

### 🔍 Understand a segment
```bash
icpgraph explain "Mid-market SaaS" --graph icp-out/graph.json
```

## CLI Commands

| Command | Purpose |
|---------|---------|
| `icpgraph score <path>` | Build ICP graph from data files |
| `icpgraph segment` | View segment analysis |
| `icpgraph query "..."` | Ask natural language questions about your ICP |
| `icpgraph path A B` | Find relationship path between entities |
| `icpgraph explain X` | Get detailed info about a segment or company |
| `icpgraph watch <path>` | Watch directory for changes and auto-rebuild |

## How It Works

### 1. **Detect** 📂
Finds and classifies your input files:
- CRM exports (CSV, XLSX)
- Customer transcripts (TXT, MD)
- Sales documents (PDF, DOCX)
- Product code (Python, JS, Go, Rust, Java, etc.)

### 2. **Extract** 🔍
Pulls structured data and semantic information:
- **Deterministic**: AST parsing for code, CSV headers/data
- **Semantic**: LLM-powered extraction of personas, pain points, features, competitors

### 3. **Build** 🔗
Creates a knowledge graph linking:
- `Company` → `Persona` (who buys?)
- `Persona` → `PainPoint` (what problems?)
- `PainPoint` → `Feature` (what solves it?)
- `Company` → `Segment` (market fit)

### 4. **Score** ⭐
Ranks companies and segments by ICP alignment using:
- Evidence count (how many mentions)
- Weight (how important)
- Community detection (which segments cluster together)

### 5. **Export** 📤
Generate outputs for downstream use:
- `graph.json` - Full networkx MultiDiGraph
- `graph.html` - Interactive D3.js visualization
- `ICP_REPORT.md` - Human-readable analysis
- Neo4j Cypher scripts for database import
- Obsidian wiki for knowledge browsing

## ICP Model

The graph supports 12 core ICP node types:

| Type | Meaning |
|------|---------|
| `Company` | Prospect or customer |
| `Segment` | Market segment (e.g., "Mid-market SaaS") |
| `Persona` | Buyer role (e.g., "VP of Engineering") |
| `PainPoint` | Customer problem |
| `UseCase` | How your product helps |
| `Feature` | Product capability |
| `Integration` | API/tool your users need |
| `Competitor` | Alternative solution |
| `BuyingSignal` | Indicator of purchase intent |
| `Objection` | Customer hesitation |
| `Trigger` | Event that enables sale |
| `Industry` | Vertical or sector |

Each node tracks:
- **`icp_weight`**: How important to your ICP (0-1)
- **`evidence_count`**: How many data sources mention it

## Use with Claude Code

icpgraph is available as a Claude Code skill:

```
/icp score ~/customer-data
/icp query "What's our strongest segment?"
```

This integrates graph querying into your Claude Code workflow.

## MCP Server (Model Context Protocol)

Run icpgraph as an MCP server for Claude or other AI tools:

```bash
python -m icpgraph.serve icp-out/graph.json
```

Exposes:
- **`score_company`** - Score a new company against your ICP
- **`segment_heatmap`** - View segment-by-feature alignment matrix
- Graph navigation tools (node search, path finding, etc.)

## Supported File Types

### Structured Data
- **CSV/Excel**: CRM exports, customer lists, survey responses
- **Code**: Python, JavaScript, TypeScript, Go, Rust, Java, C/C++, Ruby, PHP, Kotlin, Scala, Swift, Lua, Zig, PowerShell, Elixir, Objective-C, Julia, Verilog

### Unstructured Data
- **Text**: Markdown, plain text transcripts, emails
- **Documents**: PDF, Word (.docx), PowerPoint (.pptx)
- **Audio**: MP3, WAV, M4A (auto-transcribed with Whisper)
- **Web**: Twitter/X, arXiv papers, generic webpages, YouTube

## Installation Options

### Standard Install
```bash
pip install .
```

### With Video Support (Whisper transcription)
```bash
pip install ".[video]"
```

### With Neo4j Export
```bash
pip install ".[neo4j]"
```

### With All Features
```bash
pip install ".[all]"
```

## Development

### Running Tests

```bash
# Test core ICP functionality
python -m pytest tests/test_icp_*.py -v

# Test specific workflow
python -m pytest tests/test_extract.py tests/test_score.py -v

# Test extraction for a specific language
python -m pytest tests/test_languages.py -k "python" -v
```

### Watch Mode (Auto-rebuild on file change)

```bash
icpgraph watch ~/my-customer-data --debounce 2.0
```

Useful during development—automatically rebuilds the graph when source files change.

### Check Installation

```bash
icpgraph --version
icpgraph validate ~/my-customer-data
```

## Troubleshooting

### "Module not found" error
Make sure you've installed icpgraph:
```bash
pip install -e .
```

### Large corpus slow to process
- Use `--skip-semantic` to skip LLM extraction and only parse deterministic data
- Split data into smaller directories and process separately
- Check available RAM—large graphs require memory

### Graph not updating
Use `icpgraph watch` to auto-detect changes, or manually rebuild:
```bash
rm -rf icp-out/cache
icpgraph score .
```

## Project Status

✅ **Migration complete**: Fully migrated from `graphify` to `icpgraph`. All core features working.

## Contributing

Found a bug or have a feature idea? Open an issue or submit a PR. 

For security issues, please report privately to the maintainers.

## License

See LICENSE file.

---

**Questions?** Check the inline help:
```bash
icpgraph --help
icpgraph score --help
```

Or explore the interactive graph visualization in `icp-out/graph.html` after your first run.
