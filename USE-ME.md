# icpgraph - ICP Scoring & Graph Engine

**Transform CRM data, transcripts, and docs into a knowledge graph that scores your Ideal Customer Profile (ICP) fit.**

---

## Table of Contents

1. [Quick Start (5 minutes)](#quick-start)
2. [Installation](#installation)
3. [Input Data Formats](#input-data-formats)
4. [Running icpgraph](#running-icpgraph)
5. [Understanding Output](#understanding-output)
6. [Scoring Explained](#scoring-explained)
7. [Real-World Example](#real-world-example)
8. [Advanced Usage](#advanced-usage)
9. [Troubleshooting](#troubleshooting)

---

## Quick Start

### 1. Prepare your data folder

```bash
mkdir my_corpus
cd my_corpus

# Add files: CSV with company data
echo 'company,industry,stage,won,persona,pain,features_needed
Acme Corp,Finance,deal_won,true,VP Eng,Cant scale,Auto-scaling
TechStartup Inc,SaaS,demo,false,CTO,Legacy integration,Multi-DB' > companies.csv

# Add interview transcript
echo 'Customer said: We need to scale to 100M transactions.
They mentioned compliance is blocking migration.
Sales rep: They want RBAC + SOC2.' > call_transcript.txt

# Add product docs
echo '# Our Features
- Auto-scaling infrastructure
- Multi-database connectors
- RBAC & compliance controls' > product.md
```

### 2. Run icpgraph

```bash
icpgraph score .
```

### 3. View results

```bash
# Interactive graph
open icp-out/graph.html

# Company scores
cat icp-out/ICP_REPORT.md

# Query the graph
icpgraph query "which companies have scaling pain points"
icpgraph path "Acme Corp" "Auto-scaling"
```

---

## Installation

### From source (recommended for development)

```bash
cd /path/to/icpgraph
pip install -e .
```

### Verify installation

```bash
icpgraph --help
python3 -c "from icpgraph import score; print('✓ icpgraph ready')"
```

### Install to Claude Code (recommended)

```bash
icpgraph install --platform claude
```

Then in Claude Code, type `/icp` to score a folder.

---

## Input Data Formats

### 1. CRM Export (`.csv` or `.json`)

**Auto-detected by keywords:** company, account, industry, stage, won, lost, outcome, persona, title, pain, problem, challenge

**Example CSV:**
```csv
company,industry,vertical,stage,outcome,persona,title,pain_point,competitor_threat
Acme Corp,Finance,Banking,deal_won,won,VP Engineering,Director,System doesnt scale,AWS
TechStart Ltd,SaaS,Payments,demo,lost,CTO,Head of Infrastructure,Legacy Oracle dependency,Azure
LocalShop Inc,Retail,Ecommerce,prospect,,Head IT,Manager,Training overhead too high,Shopify
```

**Columns (any mix works):**
- Company info: `company`, `account`, `org`, `customer`
- Vertical: `industry`, `vertical`, `segment`
- Deal: `stage`, `outcome`, `won`, `lost`, `deal_stage`
- Buyer: `persona`, `title`, `role`, `department`
- Problems: `pain`, `problem`, `challenge`, `objection`
- Solutions: `feature`, `capability`, `integration`, `requirement`

### 2. Interview Transcripts (`.txt` or `.md`)

**Auto-detected by keywords:** "customer said", "mentioned", "told me", "they said", speaker names (Customer:, Prospect:, Rep:)

**Example:**
```
Customer: We need to handle 10M transactions per day.
Our legacy Oracle system is a bottleneck.

Sales Rep: What about compliance?

Customer: That's the blocker right now. We need SOC2.
We mentioned this to three other vendors.

Prospect: Timeline?

Customer: Budget cycle starts next quarter.
```

**Best practices:**
- Include speaker names or labels
- Include specific quotes from customers
- Note objections and buying signals
- Mention competing solutions they evaluated

### 3. Surveys & NPS Data (`.csv` or `.json`)

**Auto-detected by keywords:** nps, satisfaction, score, survey, feedback, rating, response

**Example CSV:**
```csv
company,nps_score,satisfaction,feature_gap,compliance_blocker
Acme Corp,8,Very satisfied,Reporting tools,SOC2 attested
TechStart Ltd,4,Dissatisfied,API rate limits,Data residency
```

### 4. Product Docs (`.md`, `.txt`, `.rst`)

**Any markdown describing your product:**
- Feature list with descriptions
- Use case documentation
- Integration guides
- Pricing & packaging tiers

**Example:**
```markdown
# Auto-Scaling

Handles 10x traffic spikes without manual intervention.
Used by enterprise customers with variable workloads.

# RBAC & Compliance

Role-based access control with audit logs.
Supports SOC2, ISO27001, HIPAA compliance frameworks.
```

---

## Running icpgraph

### Basic scoring

```bash
# Score folder (auto-detects all file types)
icpgraph score ./my_data

# Score with specific path
icpgraph score ./data --graph ./icp-out/graph.json
```

### View results

```bash
# Print company scores to terminal
icpgraph score ./my_data

# Get segment heatmap
icpgraph segment ./my_data

# Export to different formats
icpgraph score ./my_data --no-viz   # Skip HTML (faster)
icpgraph score ./my_data --svg      # Also export as SVG
icpgraph score ./my_data --graphml  # Export for Gephi
```

### Query the graph (after scoring)

```bash
# Find companies with specific pain
icpgraph query "which companies mention scaling challenges"

# Trace a path between two nodes
icpgraph path "Acme Corp" "Auto-scaling"

# Get details about a node
icpgraph explain "SOC2 Compliance"

# Advanced: depth-first search
icpgraph query "what features address compliance pain" --dfs

# Control output size
icpgraph query "..." --budget 1000  # Max 1000 tokens
```

---

## Understanding Output

### Directory structure

```
icp-out/
├── graph.html              # Interactive visualization (click nodes!)
├── ICP_REPORT.md           # Markdown report - read this first
├── graph.json              # Queryable knowledge graph (for /icp explain)
├── .icpgraph_scores.json   # Company scores (used by export)
├── cache/                  # SHA256 cache (no re-extraction on rerun)
├── transcripts/            # Auto-transcribed audio (if .mp4 provided)
└── manifest.json           # File inventory
```

### ICP_REPORT.md sections

#### 1. Corpus Check
```
- crm_export: 4 files
- transcript: 2 files
- survey: 1 file
- document: 5 files
```
Shows what data was found.

#### 2. ICP Score Summary
```
- 4 companies scored
- Top score: 0.78
- Median score: 0.52

Score distribution:
- 0.0-0.2: (0)
- 0.2-0.4: (1)
- 0.4-0.6: (2)
- 0.6-0.8: (1)
- 0.8-1.0: (0)
```
Overall ICP fit distribution.

#### 3. Segment Heatmap
```
| Segment | ICP Score | Companies | Won | Lost | Top Pain Points |
| Enterprise | 0.72 | 3 | 2 | 1 | scaling, compliance, integration |
| SMB | 0.48 | 2 | 0 | 1 | cost, training, vendor lock |
```
Segment-level analysis.

#### 4. Top Companies by ICP Score
```
| Rank | Company | Score | Pain | Feature | Context | Coverage | Deal |
| 1 | Acme Corp | 0.78 | 0.85 | 0.90 | 1.00 | 0.67 | won |
| 2 | TechStartup | 0.62 | 0.70 | 0.85 | 0.45 | 0.50 | lost |
```
Individual company breakdown with component scores.

**Score components:**
- **Pain Score (35%)** — How many customer pain points you address
- **Feature Score (30%)** — How many of your features they need
- **Context Score (20%)** — Deal momentum (triggers, competitors, objections)
- **Coverage Score (15%)** — How many use cases apply to them

#### 5. Core ICP Signals (Anchor Nodes)
```
- `System scaling` (PainPoint) - 6 edges
- `Auto-scaling` (Feature) - 5 edges
- `Cloud migration` (UseCase) - 4 edges
```
Most important pain points and features in your data.

#### 6. Feature-Segment Fit Matrix
```
| Feature | Enterprise | SMB |
| Auto-scaling | 3 | 1 |
| RBAC & compliance | 3 | 0 |
| Usage-based pricing | 1 | 2 |
```
Which features matter in which segments.

#### 7. Hidden Correlations
```
- Cross-segment pain: "System scaling" mentioned by Enterprise AND SMB
- Feature ambiguity: Both won AND lost deals mention "RBAC" as critical
- Trigger+objection: Budget planning (trigger) + Vendor lock-in (objection)
```
Non-obvious patterns the graph discovered.

#### 8. Segment Details
```
- **Enterprise** (Cohesion: 0.85, ICP: 0.72)
  pain_points: scaling, compliance, integration
  features: auto-scale, RBAC, multi-DB
  objections: vendor lock-in
```
Per-segment deep dive.

#### 9. Knowledge Gaps
```
- Companies with no pain points: TechStartup Inc (1 more)
- Pain points with no mapped features: "Data residency" (1 more)
```
Where your data is incomplete.

#### 10. ICP Questions
```
- **Why doesn't auto-scaling address scaling pain for LocalShop?**
  This company mentioned scaling 6x but never connected to your auto-scaling feature.

- **Which segment values compliance more?**
  RBAC mentioned 3x in Enterprise, 0x in SMB.
```
Actionable questions the graph surfaces.

### graph.html (Interactive)

**Click a node** to see:
- Node label & type (Company, Feature, PainPoint, etc.)
- Community it belongs to
- All connected nodes (neighbors)
- ICP score (if Company node)

**Search bar** at top left — type to find nodes by label.

**Communities legend** on right — click to filter by segment.

**Node colors:**
- Company nodes: Red (poor fit) → Yellow → Green (excellent fit)
- Other nodes: Color by community/segment

**Edges:**
- Solid lines = EXTRACTED (high confidence)
- Dashed lines = INFERRED (model guessed)
- Thickness = confidence level

---

## Scoring Explained

### How ICP Score is Calculated

```
ICP Score = (0.35 × Pain) + (0.30 × Feature) + (0.20 × Context) + (0.15 × Coverage)
```

All components are scaled to [0.0, 1.0].

### 1. Pain Score (35% weight)

**Measures:** How many of their pain points you address.

Formula: Sum of connected pain points, weighted by evidence strength.

**Example:**
- Acme has 3 pain points: scaling (EXTRACTED), integration (INFERRED), compliance (EXTRACTED)
- Confidence weights: EXTRACTED=1.0, INFERRED=0.7
- Pain contribution: (1.0 + 0.7 + 1.0) = 2.7
- Max = 5.0 pain points
- Pain score = min(2.7 / 5.0, 1.0) = 0.54

**Boosts:** None. Higher pain count = higher score.

### 2. Feature Score (30% weight)

**Measures:** How many features they need AND you have.

Formula: Direct features + indirect features (via use cases) + won deal bonus.

**Example:**
- Acme directly needs: auto-scaling, RBAC (2 features)
- Via use case "cloud migration": multi-DB (1 inferred)
- Deal outcome: won (+0.20 bonus)
- Feature score = min((direct contribution) + (inferred) + 0.20, 1.0)

**Boosts:** 
- Won deals get +0.20 (0.2 = 20% boost)
- Lost deals get 0 boost

### 3. Context Score (20% weight)

**Measures:** Deal momentum and competitive landscape.

Formula: (Triggers × 0.4) + (Competitors × 0.6) - (Objections × 0.35)

**Example:**
- Acme mentions budget planning (trigger) = +0.4
- Acme competes with AWS (1 competitor) = +0.6
- Acme has vendor lock-in objection = -0.35
- Context = max(0.4 + 0.6 - 0.35, 0.0) = 0.65

**Triggers (positive):**
- Budget planning cycle
- Compliance audit
- New project kickoff
- Platform migration

**Competitors (positive signal):**
- Actively evaluating alternatives
- Shows market awareness

**Objections (negative):**
- Vendor lock-in fear
- Training overhead
- Integration complexity

### 4. Coverage Score (15% weight)

**Measures:** Breadth of applicable use cases.

Formula: Sum of use cases they match, max 3.

**Example:**
- Acme matches: cloud migration (1.0), SaaS platform build (0.7)
- Coverage = min((1.0 + 0.7) / 3.0, 1.0) = 0.57

---

## Real-World Example

### Input Data

**companies.csv:**
```csv
company,industry,stage,won,pain,features_needed
Acme Corp,Finance,deal_won,true,System cant scale to 10M tx/day,Auto-scaling + RBAC
TechStartup Inc,SaaS,demo,false,Legacy Oracle dependency,Multi-DB connectors
CloudNative Labs,Enterprise,poc,true,SOC2 audit blocking migration,RBAC + compliance
LocalRetail Ltd,Retail,lost,false,Team training too high,Self-service + low-code
```

**call_transcript.txt:**
```
Acme Corp:
Customer: We process 2M transactions daily, need 10x headroom.
Sales: That's classic auto-scaling use case.
Customer: Also need compliance controls for audit.
Competitor mentioned: AWS tried it but too expensive.

TechStartup:
Customer: Our Oracle DB is a bottleneck for real-time data.
They want multi-database support.
Customer: But we heard vendor lock-in is a concern with your platform.

CloudNative:
Customer: SOC2 audit is next month. Migration blocked without RBAC.
Sales: Our RBAC + audit logs cover that.
Customer: Budget approved for next quarter.

LocalRetail:
Customer: Need something simple for small team.
Complexity was too high. Chose Shopify instead.
```

**product.md:**
```markdown
# Auto-Scaling
Handles 10x+ traffic spikes automatically.
Used by 100+ finance/fintech companies.

# Multi-Database Support
Connect Oracle, Postgres, MySQL, MongoDB.
Real-time data sync across databases.

# RBAC & Compliance
Role-based access with audit logs.
SOC2 Type II, ISO27001, HIPAA certified.

# Use Cases
- Cloud migration (infrastructure modernization)
- Platform scaling (handle growth)
- Data integration (multi-source analytics)
```

### Output: ICP Scores

```
Rank | Company | Score | Pain | Feature | Context | Coverage | Deal | Segment
1    | Acme Corp | 0.78 | 0.85 | 0.95 | 1.00 | 0.67 | WON | Enterprise
2    | CloudNative Labs | 0.71 | 0.80 | 0.90 | 0.65 | 0.50 | WON | Enterprise
3    | TechStartup Inc | 0.52 | 0.70 | 0.85 | 0.20 | 0.33 | LOST | Enterprise
4    | LocalRetail Ltd | 0.21 | 0.30 | 0.40 | 0.00 | 0.00 | LOST | SMB
```

### Interpretation

**Acme Corp (0.78) — Excellent Fit**
- ✅ Strong pain match (0.85) — scaling is their #1 problem
- ✅ Strong feature match (0.95) — auto-scaling + RBAC solve it
- ✅ Excellent context (1.00) — budget allocated, competing with AWS
- ✅ Deal won — validates the prediction
- 🎯 **Action:** Use as reference customer case study

**CloudNative Labs (0.71) — Good Fit**
- ✅ Strong pain match (0.80) — SOC2 audit is blocker
- ✅ Strong feature match (0.90) — RBAC + compliance controls
- ⚠️ Medium context (0.65) — budget next quarter (not immediate)
- ✅ Deal won — validates the prediction
- 🎯 **Action:** Upsell additional features (data integration)

**TechStartup Inc (0.52) — Moderate Fit**
- ✅ Pain match (0.70) — multi-DB dependency is real
- ✅ Feature match (0.85) — have the solution
- ❌ Poor context (0.20) — objection (vendor lock-in) dominates
- ❌ Deal lost — validates the prediction
- 🎯 **Action:** Address vendor lock-in concerns before next outreach

**LocalRetail Ltd (0.21) — Poor Fit**
- ❌ Weak pain match (0.30) — training complexity isn't your pain to solve
- ❌ Weak feature match (0.40) — need low-code, you have enterprise features
- ❌ No context signals (0.00) — no triggers, no competitors mentioned
- ❌ Deal lost — validates the prediction
- 🎯 **Action:** Skip this segment, focus on Enterprise

### Segment Analysis

```
Enterprise (2 won, 1 lost):
  Avg ICP: 0.67
  Pain focus: scaling, compliance, integration
  Feature demand: auto-scale, RBAC, multi-DB
  Buy signal: budget cycles, regulatory pressure
  
SMB (0 won, 1 lost):
  Avg ICP: 0.21
  Pain focus: cost, training, simplicity
  Feature demand: ease of use, low overhead
  Buy signal: none detected
  
→ Recommendation: Focus sales on Enterprise, refocus SMB messaging on ease-of-use
```

---

## Advanced Usage

### Custom Scoring Weights

**Change the ICP formula** (default: 35% pain, 30% feature, 20% context, 15% coverage):

```bash
# Via CLI (feature-heavy scoring)
icpgraph score . --weights pain=0.25,feature=0.45,context=0.20,coverage=0.10

# Via Python API
from icpgraph.score import score_company

weights = {
    "pain": 0.25,      # Less weight on pain
    "feature": 0.45,   # More weight on features
    "context": 0.20,   # Same context weight
    "coverage": 0.10,  # Less weight on breadth
}

score = score_company(G, "acme_corp", weights=weights)
print(f"Custom ICP: {score.icp_score}")
```

### Query the Graph Programmatically

```python
from icpgraph.score import score_company
from icpgraph.analyze import hidden_correlations
import json

# Load graph
data = json.loads(Path("icp-out/graph.json").read_text())
from networkx.readwrite import json_graph
G = json_graph.node_link_graph(data)

# Score a specific company
company_scores = [score_company(G, node_id) for node_id, data in G.nodes(data=True) 
                  if data.get("node_type") == "Company"]

for score in sorted(company_scores, key=lambda s: -s.icp_score):
    print(f"{score.label}: {score.icp_score:.2f}")
    print(f"  Pain: {', '.join(score.pain_points[:3])}")
    print(f"  Features: {', '.join(score.features[:3])}")
```

### Export to Different Formats

```bash
# SVG (embeddable, no JavaScript)
icpgraph score . --svg

# GraphML (opens in Gephi, yEd)
icpgraph score . --graphml

# Neo4j Cypher (import to database)
icpgraph score . --neo4j

# Obsidian vault (navigation + search)
icpgraph score . --obsidian --obsidian-dir ~/vaults/icp
```

### Watch for Changes

Auto-rebuild graph as files change:

```bash
# Watch folder, rebuild on change
icpgraph watch ./my_data

# Code changes: instant (AST only, no LLM)
# Doc/image changes: notify you to run --update
```

### Incremental Updates

```bash
# Re-extract only changed files
icpgraph score . --update

# Cluster only (no re-extraction)
icpgraph cluster-only .
```

---

## Troubleshooting

### "No companies scored"

**Check:** Do you have nodes with `node_type: "Company"`?

```bash
# Verify in graph.json
jq '.nodes[] | select(.node_type == "Company") | .label' icp-out/graph.json
```

**Fix:** 
- CSV must have a column matching: `company`, `account`, `org`, `customer`
- Check column names are exact match

### "Low scores for everything"

**Reason:** Pain points not connected to features.

**Check:** 
```bash
icpgraph explain "YourPainPoint"
icpgraph explain "YourFeature"
```

**Fix:**
- Ensure pain points and features are mentioned together
- Use same terminology (e.g., "scaling" not "scalability")
- Add more context in docs: "Auto-scaling solves the scaling problem"

### "Synthetic test passed but real data scores are low"

**Reason:** Real data is noisier than synthetic.

**Check:**
- Run with `--deep` mode for more aggressive extraction
- Check confidence breakdown: `confidence_breakdown` field
- Look at `AMBIGUOUS` edges in report

**Fix:**
```bash
# More aggressive INFERRED edge extraction
icpgraph score . --deep

# Reduce confidence weight of INFERRED edges
from icpgraph.score import CONFIDENCE_WEIGHTS
CONFIDENCE_WEIGHTS["INFERRED"] = 0.5  # was 0.7
```

### "graph.html not generated (>5000 nodes)"

**Reason:** Viz too large.

**Fix:**
```bash
# Skip HTML visualization
icpgraph score . --no-viz

# Generate SVG instead (lighter weight)
icpgraph score . --svg

# Reduce input size
rm icp-out/ && icpgraph score ./smaller_subset/
```

### "API key not set"

**When:** Running semantic extraction (docs, images, transcripts).

**Fix:**
```bash
# Claude Code: use Claude API key (automatic)
# CLI: set your API key
export ANTHROPIC_API_KEY="sk-ant-..."
icpgraph score .
```

---

## Best Practices

### 1. Data Quality

- **Use consistent terminology** — "scaling" not "scalability", "compliance" not "regulatory"
- **Include specific numbers** — "10M transactions", "3 competitors evaluated"
- **Quote customers directly** — "Customer said: We need..." is stronger than "needs scaling"
- **Add metadata** — company size, budget, deal status help scoring

### 2. File Organization

```
corpus/
├── crm/                  # All CRM exports here
│   ├── salesforce_q1.csv
│   └── hubspot_export.csv
├── interviews/           # Transcribed calls
│   ├── acme_discovery.txt
│   └── techstart_demo.txt
├── surveys/              # NPS, satisfaction
│   └── nps_2024.csv
└── docs/                 # Your product docs
    ├── features.md
    ├── use_cases.md
    └── pricing.md
```

### 3. Interpretation

- **High ICP (0.7+)** — Sales-ready. Use as case study.
- **Medium ICP (0.4-0.7)** — Qualified leads. Needs objection handling.
- **Low ICP (0.0-0.4)** — Wrong segment. Re-target messaging.
- **Scores changed after adding data?** Normal — graph rewires itself.

### 4. Iteration

```
1. Score initial data
2. Read ICP_REPORT.md knowledge gaps
3. Fill gaps: add more interviews, docs, data
4. Re-score (cache makes this instant)
5. Repeat until gaps are fixed
```

---

## Next Steps

1. **Prepare data** — Gather CRM, interviews, docs into a folder
2. **Run scoring** — `icpgraph score ./my_data`
3. **Read report** — `cat icp-out/ICP_REPORT.md`
4. **Query graph** — `icpgraph query "..."`
5. **Act on insights** — Use scores to prioritize sales, refine messaging

---

## Support & Questions

- **Stuck?** Run `icpgraph --help` for all commands
- **Want to understand a node?** `icpgraph explain "NodeName"`
- **Want to trace a path?** `icpgraph path "Company" "Feature"`
- **Want to modify weights?** Edit `DEFAULT_WEIGHTS` in `icpgraph/score.py`

---

**Built with:** NetworkX + Claude + Leiden clustering  
**Made for:** Sales ops, product teams, GTM strategy  
**Time to value:** ~5 minutes (after data prep)
