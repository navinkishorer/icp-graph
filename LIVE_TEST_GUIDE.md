# Live Test Guide: Real-World icpgraph Testing

Test icpgraph with actual business data in 30 minutes.

---

## Step 1: Gather Real Data (10 min)

### Option A: Use Existing Business Data

**From Salesforce/HubSpot:**
```bash
# Export your last 20 closed deals as CSV
# Columns: company, industry, deal_stage, won/lost, customer_pain, features_needed

# Example:
company,industry,deal_stage,won,pain,features_needed
Acme Bank,Finance,closed_won,true,Legacy integration nightmare,Multi-DB connectors
FinTech Labs,SaaS,closed_lost,false,Expensive infrastructure,Cost-optimized pricing
```

**From your email/Slack:**
```bash
# Find 3-5 customer discovery calls
# Copy conversation text into a .txt file

# Example: call_discovery_acme.txt
---
Customer (Acme CTO): Our main blocker is we have 5 different database systems.
Sales Rep: How does that impact your roadmap?
Customer: We can't do real-time analytics across systems. Costs us $500K annually.
Sales Rep: What competitors have you looked at?
Customer: AWS tried, but too expensive. Azure has SOC2 but no multi-DB.
---
```

**From product docs:**
```bash
# Copy your product's feature list
# Example: features.md

# Our Features
- Multi-database connectors (Postgres, Oracle, MongoDB, etc.)
- Real-time data sync
- Cost-optimized infrastructure (pay per GB queried, not reserved)
- SOC2 Type II certified
- 99.99% SLA

# Use Cases
- Data warehouse modernization
- Real-time analytics platforms
- Cost reduction (legacy to cloud)
```

### Option B: Use Sample Data

If you don't have real data, use the provided samples:

```bash
cd /Users/navinkishore/Downloads/llm-zone/graphify

# Real sample already created
ls test_corpus/
# companies.csv
# call_transcript.txt
# product.md

# Or use the synthetic test data
python3 test_icp_synthetic.py
```

---

## Step 2: Create Your Corpus Folder (5 min)

```bash
# Create folder structure
mkdir -p my_icp_test/crm
mkdir -p my_icp_test/calls
mkdir -p my_icp_test/docs

# Copy your data
cp /path/to/salesforce_export.csv my_icp_test/crm/
cp /path/to/call_transcripts.txt my_icp_test/calls/
cp /path/to/product_features.md my_icp_test/docs/

# Verify
ls -la my_icp_test/
```

**File naming examples (auto-detected):**
```
my_icp_test/
├── crm/
│   ├── deals_2024_q1.csv          ← Auto: CRM (has company, pain, features_needed)
│   └── closed_opportunities.csv    ← Auto: CRM
├── calls/
│   ├── acme_discovery.txt          ← Auto: TRANSCRIPT (has "customer said", speaker names)
│   └── techstart_demo.txt
├── docs/
│   ├── feature_list.md             ← Auto: DOCUMENT
│   ├── use_cases.md
│   └── pricing.md
└── survey/
    └── nps_responses.csv           ← Auto: SURVEY (has nps, satisfaction)
```

---

## Step 3: Run icpgraph Scoring (3 min)

```bash
cd my_icp_test

# Score your corpus
icpgraph score .

# Watch progress
# [icpgraph] Detecting files...
# [icpgraph] Found: 3 CSV, 2 TXT, 3 MD
# [icpgraph] Extracting (Part A: deterministic)...
# [icpgraph] Extracting (Part B: semantic - may take 30s)...
# [icpgraph] Building graph (21 nodes, 18 edges)...
# [icpgraph] Scoring companies...
# [icpgraph] Clustering (3 communities)...
# [icpgraph] Report written to icp-out/ICP_REPORT.md
```

---

## Step 4: Review Output (5 min)

### Quick View: Terminal

```bash
# See company scores
icpgraph score . 2>&1 | grep -A 50 "SCORING"

# Sample output:
# 1. Acme Bank — 0.78 ICP (pain: 0.85, features: 0.90, context: 1.00, coverage: 0.67)
#    Pain Points: legacy integration, real-time analytics gap
#    Features: Multi-DB, cost optimization, SOC2
#    Deal: WON
#
# 2. FinTech Labs — 0.52 ICP (pain: 0.70, features: 0.85, context: 0.20, coverage: 0.33)
#    Pain Points: expensive infrastructure
#    Features: Cost optimization
#    Deal: LOST
#    ⚠️ Objection: Too expensive (competitor offer cheaper)
```

### Read Report

```bash
cat icp-out/ICP_REPORT.md

# Sections to focus on:
# 1. ICP Score Summary — overall fit distribution
# 2. Top Companies by ICP Score — ranked prospects
# 3. Segment Heatmap — which verticals match best
# 4. Core ICP Signals — your most important pain/features
# 5. Hidden Correlations — surprising patterns
# 6. Knowledge Gaps — where data is incomplete
```

### Interactive View: Browser

```bash
# Open the graph
open icp-out/graph.html

# Click on:
# - Red nodes = poor fit companies
# - Green nodes = excellent fit companies
# - Pain point nodes (purple/orange) = customer problems
# - Feature nodes (blue) = your solutions
# - Edges = connections/relationships

# Search box: type "scaling" or "compliance" to find related companies
# Communities (right sidebar): toggle to show/hide by segment
```

---

## Step 5: Query the Graph (5 min)

Ask specific questions:

```bash
# Find companies with scaling pain
icpgraph query "which companies mention scaling issues"

# Find what features solve compliance pain
icpgraph query "what features address compliance requirements"

# Trace how Acme connects to your features
icpgraph path "Acme Bank" "Multi-DB connectors"

# Explain a node in detail
icpgraph explain "Cost optimization"
```

**Example output:**
```
→ icpgraph path "Acme Bank" "Multi-DB connectors"

Found path (2 hops):
1. Acme Bank (Company)
   └─ [has_pain_point] ─→ Legacy integration (PainPoint)
      └─ [requires_feature] ─→ Multi-DB connectors (Feature)

Confidence: EXTRACTED (high confidence)
Source: crm/deals_2024_q1.csv (Acme Bank mentions pain)
        docs/feature_list.md (Features resolve this pain)
```

---

## Step 6: Validate Results (2 min)

### Check: Do scores match reality?

**Question:** Look at top 3 companies by ICP score. Do you remember them closing deals?

```bash
# From report:
# 1. Acme Bank — 0.78 ICP — Deal: WON ✅
# 2. CloudFirst Corp — 0.71 ICP — Deal: WON ✅
# 3. DataServices Inc — 0.65 ICP — Deal: LOST ❓ (Expected: close soon)

# If top-scoring companies are your actual wins → ✅ Model is working
# If top-scoring company is someone you lost → Investigate why
# If top-scoring company you haven't closed → prioritize them
```

### Check: Do pain points make sense?

```bash
# From report: Top pain points
# - Legacy database integration (8 companies)
# - Real-time data requirements (6 companies)
# - Compliance/SOC2 (5 companies)

# Question: Are these YOUR pain points to solve?
# If yes → ✅ Good ICP signal
# If no → Consider if you're targeting wrong segment
```

### Check: Do segments match your sales strategy?

```bash
# From report: Segment Heatmap
# | Segment | Score | Companies | Won | Lost |
# | Finance/Banking | 0.72 | 8 | 5 | 3 |
# | SaaS/Tech | 0.55 | 12 | 3 | 9 |
# | Retail/Ecommerce | 0.38 | 4 | 0 | 4 |

# Question: Which segment should your GTM focus on?
# → Finance has highest fit (0.72) and win rate (62%)
# → SaaS has lower fit (0.55) and poor win rate (25%)
# → Retail is poor fit (0.38) — deprioritize

# Action: If you're currently targeting SaaS, maybe pivot to Finance
```

---

## Step 7: Export & Share Results (5 min)

### Export for Sales Team

```bash
# HTML graph (interactive)
cp icp-out/graph.html ~/Dropbox/ICP_Graph.html

# PDF report
pandoc icp-out/ICP_REPORT.md -o ICP_Report.pdf

# CSV scores (for CRM import)
jq '.[] | {company_id, label, icp_score, segment, deal_outcome}' \
  icp-out/.icpgraph_scores.json > company_scores.csv
```

### Share Insights

**Email template:**
```
Subject: ICP Analysis Results — [Your Company]

Our analysis of [N] companies and [M] interviews identified:

✅ Best ICP Fit (Segment: Finance, Score: 0.72+)
   - Top pain: Legacy database integration
   - Key feature: Multi-DB connectors
   - Win rate: 62% (5/8 closed)

⚠️ Secondary Segment (SaaS, Score: 0.55)
   - Harder fit, lower win rate (25%)
   - Objections: Vendor lock-in, cost

❌ Poor Fit (Retail, Score: 0.38)
   - Not our market — recommend deprioritize

Detailed graph: [HTML link]
Full report: See attached ICP_Report.md
```

---

## Step 8: Real-World Actions (After analysis)

### For Sales:
- **Prioritize list:** Sort prospects by ICP score
- **Talking points:** Use pain/feature matrix from report
- **Objection handling:** Know common blocks per segment (from Hidden Correlations)
- **Target accounts:** Focus on Finance segment companies

### For Product:
- **Roadmap alignment:** Are top-requested features on your roadmap?
- **Gap analysis:** What features are missing that customers want?
- **Use case focus:** Which use cases drive highest ICP scores?

### For Marketing:
- **Messaging:** Emphasize features that solve #1 pain point
- **Segment focus:** Finance messaging ≠ SaaS messaging
- **Case studies:** Use top-scoring CLOSED deals (Acme Bank, CloudFirst Corp)

### For GTM:
- **Target account list:** Export high-ICP companies
- **Win/loss analysis:** Why did 0.65-score company lose? (Objections section)
- **Pricing strategy:** Cost-conscious segment? Feature-focused segment?

---

## Troubleshooting Live Test

### Problem: "Low scores for everything (all < 0.40)"

**Cause:** Pain points not connected to features in your data.

**Fix:**
```bash
# Edit your docs/features.md to explicitly connect:
# BAD:
# - Cost optimization

# GOOD:
# - Cost optimization: Reduces infrastructure costs for companies with legacy database costs
#   Solves the "expensive infrastructure" pain point

# Re-run
rm -r icp-out/
icpgraph score .
```

### Problem: "Top-scoring company we actually lost"

**Cause:** Missing objection/context data.

**Fix:**
```bash
# Add to your call_transcript:
# Company: FinTech Labs
# Customer: Your solution is perfect but...
# Objection: Too expensive compared to AWS
# Action: They chose competitor

# This adds objection to graph, lowers their score next run
```

### Problem: "Graph has too many nodes (>5000), can't view HTML"

**Cause:** Too much data.

**Fix:**
```bash
# Skip HTML generation
icpgraph score . --no-viz

# Or export as SVG (lighter weight)
icpgraph score . --svg

# Or reduce input size
mv old_data/ archive/
icpgraph score .
```

### Problem: "API key error when running"

**Cause:** Claude API needed for semantic extraction (docs, transcripts, images).

**Fix:**
```bash
# Set your API key
export ANTHROPIC_API_KEY="sk-ant-..."

# Or check it's in environment
echo $ANTHROPIC_API_KEY

# Re-run
icpgraph score .
```

---

## Real Test Checklist

- [ ] Data gathered (CSV, transcripts, docs)
- [ ] Corpus folder created
- [ ] `icpgraph score .` ran successfully
- [ ] Opened `icp-out/graph.html` in browser
- [ ] Read `icp-out/ICP_REPORT.md` sections 1-5
- [ ] Ran 2+ queries (`icpgraph query ...`)
- [ ] Validated scores against actual deal history
- [ ] Shared results with team
- [ ] Decided on 1 actionable change (messaging, targeting, roadmap)

---

## Next: Iterate

**After first run:**
1. Fill knowledge gaps (collect more interview data, add missing docs)
2. Adjust data (fix typos, normalize company names)
3. Re-score (cache makes this instant)
4. Compare results (are scores improving? are objections decreasing?)

**Monthly flow:**
```
Month 1: Score initial data → Identify top segments
Month 2: Focus GTM on top segment → collect win/loss data
Month 3: Re-score with new data → validate improvements
```

---

## Expected Results (By Segment)

**If you have:**
- 10+ companies + 5+ transcripts + product docs

**You should see:**
- Clear segment winner (one segment with 0.60+ ICP score, high win rate)
- Actionable pain points (3-5 clear customer problems)
- Feature gaps (1-2 features customers need but you don't have)
- Competitor landscape (who are customers evaluating?)
- Objection patterns (why do some deals lose?)

**Time to value:**
- First run: 5 minutes (see initial scores)
- Deep dive: 1 hour (understand all patterns)
- Action: 1 week (implement changes, see results)

---

**Questions?** Run `icpgraph --help` or check `USE-ME.md`
