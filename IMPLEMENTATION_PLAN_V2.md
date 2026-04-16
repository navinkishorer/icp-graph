# Implementation Plan: Best-Practice ICP Features

Full roadmap to add firmographics, LTV tracking, decision-maker roles, geography, and regulatory data.

---

## Overview

**Goal:** Transform icpgraph from "pain-feature matcher" → "complete B2B ICP scoring engine"

**Phases:** 4 (4 weeks, parallel work possible)  
**Total effort:** ~120 hours (3 weeks FTE)  
**Scope:** Backward compatible, opt-in enhancements

---

## Phase 1: Firmographics & LTV Tracking (Week 1)

Most impactful changes first.

### 1.1 Update Schema (validate.py)

**File:** `icpgraph/validate.py`

```python
# ADD node types
CORE_ICP_NODE_TYPES = {
    ...existing 12 types...,
    "CompanySize",      # "Startup" | "SMB" | "Mid-Market" | "Enterprise"
    "RevenueRange",     # "$1M-10M" | "$10M-50M" | "$50M-100M" | "$100M+"
    "CompanyAge",       # "Seed" | "Series A" | "Series B-C" | "Series D+" | "Public"
    "GeographicRegion", # "North America" | "EMEA" | "APAC" | "LATAM"
}

# ADD relation types
VALID_ICP_RELATIONS = {
    ...existing 12...,
    "has_company_size",      # Company → CompanySize
    "in_revenue_range",      # Company → RevenueRange
    "operates_in_region",    # Company → GeographicRegion
    "founded_in_stage",      # Company → CompanyAge
}

# UPDATE: Company node OPTIONAL fields
COMPANY_OPTIONAL_FIELDS = {
    "deal_value": float,        # Contract value (USD)
    "close_date": str,          # ISO 8601 date
    "churn_date": str,          # ISO 8601 date when customer left
    "support_cost": float,      # Annual cost to support
    "nps_score": float,         # Net Promoter Score
    "company_size": str,        # "Enterprise" | "SMB"
    "revenue_range": str,       # "$50M+" 
    "geographic_region": str,   # "EU" | "US"
    "employee_count": int,      # 1-999 | 1000-9999 | 10000+
}
```

**Changes needed:**
- Add 4 new node types (CompanySize, RevenueRange, CompanyAge, GeographicRegion)
- Add 4 new relation types
- Add optional fields to Company node schema
- Update validation logic

**Effort:** 2 hours

---

### 1.2 Update CSV Detection (detect.py)

**File:** `icpgraph/detect.py`

```python
# EXTEND CRM_SIGNALS to include:
CRM_SIGNALS = (
    # Existing
    "company", "account", "industry", "stage", "won", "lost",
    # NEW: Size & Revenue
    "company_size", "size", "employee_count", "employees",
    "revenue", "annual_revenue", "arr", "company_revenue",
    # NEW: Deal Quality
    "deal_value", "contract_value", "acv", "annual_contract_value",
    "close_date", "closed_date", "deal_closed",
    "churn_date", "end_date", "cancellation_date",
    "support_cost", "cost_of_serve", "cost_to_serve",
    "nps_score", "nps", "satisfaction", "customer_satisfaction",
    # NEW: Geography
    "country", "region", "location", "hq_location", "geographic_region",
    # NEW: Decision Makers (new section - see 1.4)
    "decision_maker", "buyer_role", "stakeholder_role",
)

# ADD: Size normalization function
def normalize_company_size(value: str) -> str:
    """Convert "100 employees" → "SMB", "1000 employees" → "Enterprise"."""
    if not value:
        return None
    value = str(value).strip().lower()
    
    # Parse various formats
    if "employee" in value or "head" in value:
        count = extract_number(value)
        if count < 50: return "Startup"
        if count < 500: return "SMB"
        if count < 5000: return "Mid-Market"
        return "Enterprise"
    
    # Direct size keywords
    if any(x in value for x in ["startup", "seed", "early"]): return "Startup"
    if any(x in value for x in ["smb", "small", "medium"]): return "SMB"
    if any(x in value for x in ["mid-market", "midmarket", "mid"]): return "Mid-Market"
    if any(x in value for x in ["enterprise", "large", "corporate"]): return "Enterprise"
    
    return None

# ADD: Revenue normalization
def normalize_revenue_range(value: str) -> str:
    """Convert '$5000000' → '$1M-10M'."""
    if not value:
        return None
    value = str(value).strip().lower()
    
    if any(x in value for x in ["seed", "$0-1m"]):
        return "$0-1M"
    if any(x in value for x in ["1m", "10m"]):
        return "$1M-10M"
    if any(x in value for x in ["10m", "50m"]):
        return "$10M-50M"
    if any(x in value for x in ["50m", "100m"]):
        return "$50M-100M"
    if any(x in value for x in ["100m", "500m", "billion"]):
        return "$100M+"
    
    return None

# ADD: Geographic region extraction
def infer_geographic_region(hq_country: str) -> str:
    """Map country → region."""
    regions = {
        "EMEA": ["UK", "Germany", "France", "Netherlands", "Ireland", "Spain", "Italy"],
        "APAC": ["Australia", "Japan", "Singapore", "India", "China", "South Korea"],
        "LATAM": ["Brazil", "Mexico", "Argentina", "Chile"],
        "North America": ["United States", "Canada"],
    }
    for region, countries in regions.items():
        if any(c in hq_country for c in countries):
            return region
    return None
```

**Changes needed:**
- Add 15+ new column keywords
- Add 3 normalization functions
- Call normalization during CSV parsing

**Effort:** 3 hours

---

### 1.3 Update CSV Parser (extract.py)

**File:** `icpgraph/extract.py`

```python
# ADD: parse_crm_csv_enhanced() function (extends existing)
def parse_crm_csv_enhanced(path: Path) -> dict:
    """Parse CRM CSV with new firmographic columns."""
    nodes = []
    edges = []
    
    with open(path) as f:
        reader = csv.DictReader(f)
        for row in reader:
            company_id = row.get("company") or row.get("account")
            
            company_node = {
                "id": company_id,
                "label": company_id,
                "node_type": "Company",
                "source_file": str(path),
                "file_type": "crm_export",
                # NEW: Firmographic fields
                "deal_value": parse_float(row.get("deal_value")),
                "close_date": row.get("close_date"),
                "churn_date": row.get("churn_date"),
                "support_cost": parse_float(row.get("support_cost")),
                "nps_score": parse_float(row.get("nps_score")),
                "company_size": normalize_company_size(row.get("company_size")),
                "revenue_range": normalize_revenue_range(row.get("revenue")),
                "geographic_region": infer_geographic_region(row.get("country")),
                "employee_count": parse_int(row.get("employee_count")),
            }
            nodes.append(company_node)
            
            # NEW: Create CompanySize node if present
            if company_node["company_size"]:
                nodes.append({
                    "id": f"size_{company_node['company_size']}",
                    "label": company_node["company_size"],
                    "node_type": "CompanySize",
                    "source_file": str(path),
                })
                edges.append({
                    "source": company_id,
                    "target": f"size_{company_node['company_size']}",
                    "relation": "has_company_size",
                    "confidence": "EXTRACTED",
                    "source_file": str(path),
                })
            
            # NEW: Create RevenueRange node
            if company_node["revenue_range"]:
                nodes.append({
                    "id": f"revenue_{company_node['revenue_range']}",
                    "label": company_node["revenue_range"],
                    "node_type": "RevenueRange",
                    "source_file": str(path),
                })
                edges.append({
                    "source": company_id,
                    "target": f"revenue_{company_node['revenue_range']}",
                    "relation": "in_revenue_range",
                    "confidence": "EXTRACTED",
                    "source_file": str(path),
                })
            
            # NEW: Create GeographicRegion node
            if company_node["geographic_region"]:
                nodes.append({
                    "id": f"region_{company_node['geographic_region']}",
                    "label": company_node["geographic_region"],
                    "node_type": "GeographicRegion",
                    "source_file": str(path),
                })
                edges.append({
                    "source": company_id,
                    "target": f"region_{company_node['geographic_region']}",
                    "relation": "operates_in_region",
                    "confidence": "EXTRACTED",
                    "source_file": str(path),
                })
    
    return {"nodes": nodes, "edges": edges}
```

**Effort:** 4 hours

---

### 1.4 Update Scoring (score.py)

**File:** `icpgraph/score.py`

```python
# ADD: LTV calculation
def calculate_ltv(G: nx.Graph, company_id: str) -> float:
    """Calculate Lifetime Value = (contract_value × years_active) - support_cost."""
    node_data = G.nodes[company_id]
    
    deal_value = node_data.get("deal_value") or 0.0
    close_date = node_data.get("close_date")
    churn_date = node_data.get("churn_date")
    support_cost = node_data.get("support_cost") or 0.0
    
    if not close_date:
        return 0.0
    
    # Calculate years active
    from datetime import datetime
    close_dt = datetime.fromisoformat(close_date)
    churn_dt = datetime.fromisoformat(churn_date) if churn_date else datetime.now()
    years_active = (churn_dt - close_dt).days / 365.25
    
    # LTV = (annual contract value × years retained) - support costs
    ltv = (deal_value * years_active) - (support_cost * years_active)
    return max(ltv, 0.0)

# ADD: Quality score (new component)
def quality_score(G: nx.Graph, company_id: str) -> float:
    """Score based on LTV and customer quality metrics."""
    ltv = calculate_ltv(G, company_id)
    nps = G.nodes[company_id].get("nps_score") or 5.0
    
    # Normalize: LTV of $500K gets score of 1.0
    ltv_score = min(ltv / 500_000, 1.0)
    
    # NPS: 70+ = good, <30 = bad
    nps_score = max(0, min((nps - 30) / 40, 1.0))
    
    # Combined quality score (40% LTV, 60% NPS)
    quality = (0.4 * ltv_score) + (0.6 * nps_score)
    return min(quality, 1.0)

# UPDATE: score_company() signature
def score_company(G: nx.Graph, company_id: str, weights: dict | None = None) -> ICPScore:
    weights = {**DEFAULT_WEIGHTS, **(weights or {})}
    
    # ...existing pain, feature, context, coverage scores...
    
    # NEW: Add quality score
    quality = quality_score(G, company_id)
    
    # NEW: Calculate weighted ICP including quality
    # Original formula: 0.35 pain + 0.30 feature + 0.20 context + 0.15 coverage
    # New formula: weight quality at 15%, reduce others proportionally
    icp_score = _clamp(
        (weights.get("pain", 0.35) * pain_score * 0.85) +
        (weights.get("feature", 0.30) * feature_score * 0.85) +
        (weights.get("context", 0.20) * context_score * 0.85) +
        (weights.get("coverage", 0.15) * coverage_score * 0.85) +
        (0.15 * quality)  # NEW: 15% weight on quality
    )
    
    # NEW: Add fields to ICPScore
    return ICPScore(
        ...existing fields...,
        lifetime_value=calculate_ltv(G, company_id),
        quality_score=round(quality, 4),
        company_size=G.nodes[company_id].get("company_size"),
        geographic_region=G.nodes[company_id].get("geographic_region"),
    )

# UPDATE: ICPScore dataclass
@dataclass
class ICPScore:
    ...existing fields...,
    lifetime_value: float = 0.0  # NEW
    quality_score: float = 0.0   # NEW
    company_size: str | None = None  # NEW
    geographic_region: str | None = None  # NEW
```

**Changes needed:**
- Add LTV calculation function
- Add quality score function
- Update scoring formula (add 15% weight to quality)
- Extend ICPScore dataclass
- Update all company scoring calls

**Effort:** 5 hours

---

### 1.5 Update Report (report.py)

**File:** `icpgraph/report.py`

```python
# UPDATE: _render_icp_report() — add new sections

# ADD after "ICP Score Summary" section:
def _render_icp_report(...):
    lines = [
        ...existing sections...
        
        # NEW section after segment heatmap:
        "", "## Quality Metrics by Segment",
        "| Segment | Avg LTV | Avg NPS | Churn | Quality Score |",
        "| --- | --- | --- | --- | --- |",
    ]
    
    for segment_id, scores in segment_quality.items():
        lines.append(
            f"| {label} | ${scores['avg_ltv']:,.0f} | {scores['avg_nps']:.1f} | "
            f"{scores['churn_pct']:.0f}% | {scores['quality']:.2f} |"
        )
    
    # ADD: LTV-based ranking (not just ICP score)
    lines += [
        "", "## Top Companies by Lifetime Value",
        "| Rank | Company | LTV | Contract | Years Active | ICP Score |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    
    ltv_sorted = sorted(company_scores, key=lambda s: s.lifetime_value, reverse=True)
    for rank, score in enumerate(ltv_sorted[:10], 1):
        lines.append(
            f"| {rank} | {score.label} | ${score.lifetime_value:,.0f} | "
            f"${score.get('deal_value', 0):,.0f} | {years_active:.1f} | {score.icp_score:.2f} |"
        )
    
    # ADD: Geographic fit analysis
    lines += [
        "", "## Geographic Fit Analysis",
        "| Region | ICP Score | Companies | Top Industry |",
        "| --- | --- | --- | --- |",
    ]
    
    # ADD: Company Size segment analysis
    lines += [
        "", "## Fit by Company Size",
        "| Size | ICP Score | Count | Avg LTV | Win Rate |",
        "| --- | --- | --- | --- | --- |",
    ]
```

**Effort:** 3 hours

---

### 1.6 Update Tests

**File:** `tests/test_score_v2.py` (new)

```python
def test_ltv_calculation():
    """Test LTV calculation: (contract_value × years_active) - support_cost."""
    G = nx.Graph()
    G.add_node("company1", 
        node_type="Company",
        deal_value=100000,  # $100K contract
        close_date="2024-01-01",
        churn_date="2026-01-01",  # 2 years active
        support_cost=10000,  # $10K/year = $20K total
    )
    
    ltv = calculate_ltv(G, "company1")
    assert ltv == 180000  # (100K × 2) - 20K = 180K

def test_quality_score():
    """Quality score should boost high-LTV, high-NPS companies."""
    G = nx.Graph()
    G.add_node("good_customer", 
        node_type="Company",
        deal_value=500000,
        close_date="2024-01-01",
        churn_date=None,  # Still active
        support_cost=5000,
        nps_score=75,  # Good NPS
    )
    
    quality = quality_score(G, "good_customer")
    assert quality > 0.8  # High quality

def test_firmographic_scoring():
    """ICP score should boost Enterprise customers over SMB."""
    G = nx.Graph()
    # Add Enterprise company with pain + features
    # Add SMB company with same pain + features
    # Enterprise score should be higher
    
    enterprise_score = score_company(G, "enterprise_co")
    smb_score = score_company(G, "smb_co")
    assert enterprise_score.icp_score > smb_score.icp_score

def test_csv_normalization():
    """CSV parser should normalize size/revenue/region."""
    assert normalize_company_size("50 employees") == "SMB"
    assert normalize_company_size("5000 employees") == "Mid-Market"
    assert normalize_revenue_range("$5M revenue") == "$1M-10M"
    assert infer_geographic_region("Germany") == "EMEA"
```

**Effort:** 3 hours

---

### Phase 1 Summary

| File | Changes | Hours |
|------|---------|-------|
| validate.py | Add 4 node types, 4 relations | 2 |
| detect.py | Add 15+ keywords, 3 functions | 3 |
| extract.py | Parse new fields, create nodes | 4 |
| score.py | LTV calc, quality score, update formula | 5 |
| report.py | 3 new sections (quality, LTV, geo) | 3 |
| test_score_v2.py | 5+ new tests | 3 |

**Phase 1 Total: 20 hours**

**Output:** Companies scored by LTV + quality + firmographics. Clear best-customer identification.

---

## Phase 2: Decision-Maker Roles (Week 2)

### 2.1 Update Schema

**File:** `icpgraph/validate.py`

```python
# ADD node type
CORE_ICP_NODE_TYPES = {
    ...all existing...,
    "DecisionMaker",  # Specific buyer role in committee
    "BuyingRole",     # Generic role (Technical, Financial, Executive, Compliance)
}

# ADD relations
VALID_ICP_RELATIONS = {
    ...all existing...,
    "includes_decision_maker",  # Company → DecisionMaker
    "has_buying_role",          # DecisionMaker → BuyingRole
    "influences_decision",      # DecisionMaker → decision outcome
}
```

**Effort:** 1 hour

---

### 2.2 Update CSV Detection

**File:** `icpgraph/detect.py`

```python
# EXTEND CRM_SIGNALS
CRM_SIGNALS = (
    ...all existing...,
    # NEW: Decision makers
    "decision_maker", "buyer", "stakeholder",
    "role", "title", "position", "job_title",
    "buying_role", "buyer_type", "committee",
)

# ADD: Decision-maker extraction
def extract_decision_makers(company_data: dict) -> list[dict]:
    """Extract decision-maker info from company row."""
    makers = []
    
    role = company_data.get("role") or company_data.get("title")
    name = company_data.get("decision_maker") or company_data.get("contact_name")
    
    if not role:
        return makers
    
    # Classify role type
    role_lower = role.lower()
    if any(x in role_lower for x in ["cto", "engineer", "technical", "architect"]):
        buying_role = "Technical"
    elif any(x in role_lower for x in ["cfo", "finance", "accounting"]):
        buying_role = "Financial"
    elif any(x in role_lower for x in ["ceo", "coo", "president", "executive"]):
        buying_role = "Executive"
    elif any(x in role_lower for x in ["legal", "compliance", "security"]):
        buying_role = "Compliance"
    else:
        buying_role = "Other"
    
    makers.append({
        "name": name,
        "role": role,
        "buying_role": buying_role,
    })
    
    return makers
```

**Effort:** 2 hours

---

### 2.3 Update Extract

**File:** `icpgraph/extract.py`

```python
def parse_crm_csv_with_decision_makers(path: Path) -> dict:
    """Extract decision-makers from CRM CSV."""
    nodes = []
    edges = []
    
    with open(path) as f:
        reader = csv.DictReader(f)
        for row in reader:
            company_id = row.get("company")
            
            # Extract decision-makers
            makers = extract_decision_makers(row)
            for maker in makers:
                # Create DecisionMaker node
                maker_id = f"dm_{company_id}_{maker['role']}"
                nodes.append({
                    "id": maker_id,
                    "label": f"{maker['name']} ({maker['role']})" if maker['name'] else maker['role'],
                    "node_type": "DecisionMaker",
                    "source_file": str(path),
                    "role": maker['role'],
                    "buying_role": maker['buying_role'],
                })
                
                # Create BuyingRole node
                role_id = f"brole_{maker['buying_role']}"
                nodes.append({
                    "id": role_id,
                    "label": maker['buying_role'],
                    "node_type": "BuyingRole",
                    "source_file": str(path),
                })
                
                # Link company → decision maker
                edges.append({
                    "source": company_id,
                    "target": maker_id,
                    "relation": "includes_decision_maker",
                    "confidence": "EXTRACTED",
                    "source_file": str(path),
                })
                
                # Link decision maker → buying role
                edges.append({
                    "source": maker_id,
                    "target": role_id,
                    "relation": "has_buying_role",
                    "confidence": "EXTRACTED",
                    "source_file": str(path),
                })
    
    return {"nodes": nodes, "edges": edges}
```

**Effort:** 3 hours

---

### 2.4 Update Transcript Extraction

**File:** `icpgraph/extract.py`

```python
# ADD: Extract decision-makers from transcripts
def extract_decision_makers_from_transcript(text: str) -> list[dict]:
    """Extract decision-maker signals from interview transcript."""
    makers = []
    
    # Pattern: "The CTO said..." or "Finance is concerned..."
    patterns = [
        (r"(CTO|chief technology officer).*?said", "Technical"),
        (r"(CFO|chief financial officer).*?said", "Financial"),
        (r"(CEO|chief executive|president).*?said", "Executive"),
        (r"(legal|compliance|security|audit).*?said", "Compliance"),
        (r"finance.*?concerned", "Financial"),
        (r"engineering.*?wants", "Technical"),
        (r"executive.*?requires", "Executive"),
    ]
    
    for pattern, role in patterns:
        if re.search(pattern, text, re.IGNORECASE):
            makers.append({
                "role": role,
                "confidence": "INFERRED",
                "source": "transcript",
            })
    
    return makers
```

**Effort:** 2 hours

---

### 2.5 Update Analysis

**File:** `icpgraph/analyze.py`

```python
# ADD: Buying committee analysis
def analyze_buying_committee(G: nx.Graph, company_id: str) -> dict:
    """Analyze company's buying committee complexity."""
    decision_makers = [
        neighbor for neighbor in G.neighbors(company_id)
        if G.nodes[neighbor].get("node_type") == "DecisionMaker"
    ]
    
    roles = [
        G.nodes[dm].get("buying_role") 
        for dm in decision_makers
    ]
    
    return {
        "committee_size": len(decision_makers),
        "roles": list(set(roles)),
        "complexity": "simple" if len(roles) <= 1 else "moderate" if len(roles) == 2 else "complex",
        "has_blocker": "Compliance" in roles,  # Compliance can block
        "requires_consensus": len(roles) > 2,
    }

# ADD: Role-specific pain analysis
def analyze_pain_by_role(G: nx.Graph, company_id: str) -> dict:
    """Map pain points to decision-maker roles."""
    decision_makers = [
        neighbor for neighbor in G.neighbors(company_id)
        if G.nodes[neighbor].get("node_type") == "DecisionMaker"
    ]
    
    pain_by_role = {}
    for dm in decision_makers:
        role = G.nodes[dm].get("buying_role")
        
        # Map role to relevant pain types
        if role == "Technical":
            relevant_pains = ["integration", "scaling", "performance"]
        elif role == "Financial":
            relevant_pains = ["cost", "budget", "roi"]
        elif role == "Compliance":
            relevant_pains = ["compliance", "security", "audit"]
        elif role == "Executive":
            relevant_pains = ["revenue", "growth", "timeline"]
        
        pain_by_role[role] = relevant_pains
    
    return pain_by_role
```

**Effort:** 3 hours

---

### 2.6 Update Report

**File:** `icpgraph/report.py`

```python
# ADD: Buying committee analysis section
lines += [
    "", "## Buying Committee Analysis",
    "| Company | Committee Size | Roles | Complexity | Has Blocker |",
    "| --- | --- | --- | --- | --- |",
]

for score in company_scores:
    committee = analyze_buying_committee(G, score.company_id)
    roles = ", ".join(committee["roles"])
    blocker = "Yes (Compliance)" if committee["has_blocker"] else "No"
    lines.append(
        f"| {score.label} | {committee['committee_size']} | {roles} | "
        f"{committee['complexity']} | {blocker} |"
    )

# ADD: Sales playbook by role
lines += [
    "", "## Sales Playbooks by Decision-Maker Role",
    "",
    "### Technical Buyers (CTO, VP Engineering)",
    "- Focus: Integration, scalability, performance",
    "- Pain points: Legacy systems, multi-DB complexity",
    "- Talking points: Architecture, API, real-time sync",
    "",
    "### Financial Buyers (CFO, VP Finance)",
    "- Focus: Cost, ROI, budget alignment",
    "- Pain points: Infrastructure costs, support expenses",
    "- Talking points: Per-unit pricing, cost reduction case studies",
    ...
]
```

**Effort:** 2 hours

---

### 2.7 Update Tests

**File:** `tests/test_decision_makers.py` (new)

```python
def test_decision_maker_extraction():
    """Extract decision-makers from CSV."""
    makers = extract_decision_makers({
        "role": "VP Engineering",
        "decision_maker": "Alice Chen",
    })
    assert len(makers) == 1
    assert makers[0]["buying_role"] == "Technical"

def test_buying_committee_analysis():
    """Analyze company's buying committee size and complexity."""
    committee = analyze_buying_committee(G, "acme_corp")
    assert committee["committee_size"] >= 1
    assert "Technical" in committee["roles"]
    assert committee["complexity"] in ["simple", "moderate", "complex"]

def test_role_specific_pain():
    """Different roles have different pain points."""
    pain_map = analyze_pain_by_role(G, "acme_corp")
    assert "cost" in pain_map.get("Financial", [])
    assert "integration" in pain_map.get("Technical", [])
```

**Effort:** 2 hours

---

### Phase 2 Summary

| Item | Hours |
|------|-------|
| Schema (validate.py) | 1 |
| Detection (detect.py) | 2 |
| Extraction (extract.py) | 5 |
| Analysis (analyze.py) | 3 |
| Reporting (report.py) | 2 |
| Tests | 2 |

**Phase 2 Total: 15 hours**

**Output:** Sales teams get role-specific playbooks. Know who to target and what to say.

---

## Phase 3: Geography & Regulatory (Week 3)

### 3.1 Update Schema

**File:** `icpgraph/validate.py`

```python
CORE_ICP_NODE_TYPES = {
    ...all existing...,
    "RegulatoryRequirement",  # GDPR, HIPAA, SOC2, CCPA
    "DataResidency",          # "EU", "US", "APAC"
}

VALID_ICP_RELATIONS = {
    ...all existing...,
    "requires_compliance",     # Company → RegulatoryRequirement
    "requires_data_residency", # Company → DataResidency
    "provides_compliance",     # Feature → RegulatoryRequirement
}

# ADD to Company schema
COMPANY_OPTIONAL_FIELDS = {
    ...all existing...,
    "regulatory_requirements": list[str],  # ["GDPR", "SOC2"]
    "data_residency": str,  # "EU", "US", "APAC"
}
```

**Effort:** 1 hour

---

### 3.2 Update Detection

**File:** `icpgraph/detect.py`

```python
# EXTEND CRM_SIGNALS
CRM_SIGNALS = (
    ...all existing...,
    "regulatory", "compliance", "regulation",
    "gdpr", "hipaa", "soc2", "pci", "iso27001",
    "data_residency", "data_location", "data_region",
)

# ADD: Regulatory requirement detection
def detect_regulatory_requirements(company_data: dict) -> list[str]:
    """Extract regulatory needs from company row."""
    reqs = set()
    
    all_text = " ".join(str(v).lower() for v in company_data.values())
    
    if "gdpr" in all_text or "europe" in all_text or "eu" in all_text:
        reqs.add("GDPR")
    if "hipaa" in all_text or "healthcare" in all_text or "medical" in all_text:
        reqs.add("HIPAA")
    if "soc2" in all_text or "type ii" in all_text:
        reqs.add("SOC2")
    if "pci" in all_text or "payment" in all_text:
        reqs.add("PCI-DSS")
    if "iso27001" in all_text or "iso 27001" in all_text:
        reqs.add("ISO27001")
    if "ccpa" in all_text or "california" in all_text:
        reqs.add("CCPA")
    
    return list(reqs)

# ADD: Data residency detection
def detect_data_residency(company_data: dict, country: str) -> str:
    """Infer data residency requirements from location."""
    residency_text = company_data.get("data_residency") or country
    
    if any(x in residency_text.lower() for x in ["eu", "europe", "germany", "ireland"]):
        return "EU"
    if any(x in residency_text.lower() for x in ["us", "united states"]):
        return "US"
    if any(x in residency_text.lower() for x in ["apac", "japan", "australia", "singapore"]):
        return "APAC"
    
    return None
```

**Effort:** 2 hours

---

### 3.3 Update Extraction

**File:** `icpgraph/extract.py`

```python
def parse_crm_with_compliance(path: Path) -> dict:
    """Extract regulatory requirements from CRM."""
    nodes = []
    edges = []
    
    with open(path) as f:
        reader = csv.DictReader(f)
        for row in reader:
            company_id = row.get("company")
            
            # Extract regulatory requirements
            reqs = detect_regulatory_requirements(row)
            for req in reqs:
                req_id = f"reg_{req}"
                nodes.append({
                    "id": req_id,
                    "label": req,
                    "node_type": "RegulatoryRequirement",
                    "source_file": str(path),
                })
                edges.append({
                    "source": company_id,
                    "target": req_id,
                    "relation": "requires_compliance",
                    "confidence": "EXTRACTED",
                    "source_file": str(path),
                })
            
            # Extract data residency
            residency = detect_data_residency(row, row.get("country"))
            if residency:
                dr_id = f"residency_{residency}"
                nodes.append({
                    "id": dr_id,
                    "label": f"Data Residency: {residency}",
                    "node_type": "DataResidency",
                    "source_file": str(path),
                })
                edges.append({
                    "source": company_id,
                    "target": dr_id,
                    "relation": "requires_data_residency",
                    "confidence": "EXTRACTED",
                    "source_file": str(path),
                })
```

**Effort:** 3 hours

---

### 3.4 Update Analysis

**File:** `icpgraph/analyze.py`

```python
# ADD: Compliance fit analysis
def analyze_compliance_fit(G: nx.Graph, company_id: str) -> dict:
    """Check if company's compliance needs match your features."""
    company_reqs = [
        neighbor for neighbor in G.neighbors(company_id)
        if G.nodes[neighbor].get("node_type") == "RegulatoryRequirement"
    ]
    
    # Check if you have features that provide these
    feature_compliance = {}
    for req in company_reqs:
        req_label = G.nodes[req].get("label")
        
        # Check for features mentioning this compliance
        matching_features = [
            n for n in G.nodes
            if G.nodes[n].get("node_type") == "Feature"
            and req_label.lower() in G.nodes[n].get("label", "").lower()
        ]
        
        feature_compliance[req_label] = len(matching_features) > 0
    
    compliance_gaps = [req for req, has_feature in feature_compliance.items() if not has_feature]
    
    return {
        "required": company_reqs,
        "gaps": compliance_gaps,
        "compliance_fit": 1.0 if not compliance_gaps else max(0, 1.0 - len(compliance_gaps) / len(company_reqs)),
    }

# ADD: Geographic segment analysis
def analyze_geographic_segments(G: nx.Graph, communities: dict) -> dict:
    """Identify best-fit geographic segments."""
    geo_analysis = {}
    
    for region in ["North America", "EMEA", "APAC", "LATAM"]:
        region_companies = [
            node for node, data in G.nodes(data=True)
            if data.get("geographic_region") == region
        ]
        
        geo_analysis[region] = {
            "company_count": len(region_companies),
            "avg_icp_score": sum(...) / len(...) if region_companies else 0,
            "top_regulatory": most_common_compliance(region_companies),
        }
    
    return geo_analysis
```

**Effort:** 3 hours

---

### 3.5 Update Scoring

**File:** `icpgraph/score.py`

```python
# ADD: Compliance fit to scoring
def compliance_score(G: nx.Graph, company_id: str) -> float:
    """Score based on compliance requirement fit."""
    compliance_fit = analyze_compliance_fit(G, company_id)
    
    # High score if no gaps, lower if gaps exist
    return compliance_fit["compliance_fit"]

# UPDATE: score_company() to include compliance
icp_score = _clamp(
    (0.35 * pain_score) +
    (0.30 * feature_score) +
    (0.20 * context_score) +
    (0.15 * coverage_score) +
    (0.15 * quality) +
    (0.05 * compliance_score)  # NEW: 5% boost for compliance fit
)
```

**Effort:** 2 hours

---

### 3.6 Update Report

**File:** `icpgraph/report.py`

```python
# ADD: Geographic fit analysis
lines += [
    "", "## Geographic & Regulatory Analysis",
    "| Region | Avg ICP | Companies | Top Requirement |",
    "| --- | --- | --- | --- |",
]

for region, data in geo_analysis.items():
    top_req = ", ".join(data["top_regulatory"][:2])
    lines.append(f"| {region} | {data['avg_icp_score']:.2f} | {data['company_count']} | {top_req} |")

# ADD: Compliance gaps
lines += [
    "", "## Compliance Gaps (Where You're Not Solving)",
    "| Requirement | Gap Count | Affected Companies |",
    "| --- | --- | --- |",
]
```

**Effort:** 2 hours

---

### Phase 3 Summary

| Item | Hours |
|------|-------|
| Schema | 1 |
| Detection | 2 |
| Extraction | 3 |
| Analysis | 3 |
| Scoring | 2 |
| Reporting | 2 |

**Phase 3 Total: 13 hours**

**Output:** Regional strategy by compliance requirements. Compliance-sensitive companies separated.

---

## Phase 4: Sales Cycle & Advanced Metrics (Week 4)

### 4.1 Track Deal Velocity

**File:** `icpgraph/score.py`

```python
def deal_velocity_score(G: nx.Graph, company_id: str) -> float:
    """Score based on sales cycle length (shorter = better)."""
    close_date = G.nodes[company_id].get("close_date")
    create_date = G.nodes[company_id].get("create_date")
    
    if not (close_date and create_date):
        return 0.5  # Unknown
    
    from datetime import datetime
    cycle_days = (datetime.fromisoformat(close_date) - datetime.fromisoformat(create_date)).days
    
    # Score: <30 days = 1.0, 120 days = 0.5, >180 = 0.0
    if cycle_days < 30: return 1.0
    if cycle_days > 180: return 0.0
    return max(0, 1.0 - (cycle_days - 30) / 150)
```

**Effort:** 2 hours

---

### 4.2 Segment by Deal Value & Cycle

**File:** `icpgraph/analyze.py`

```python
def analyze_segment_economics(G: nx.Graph, companies: list[ICPScore]) -> dict:
    """Identify segment economics: deal size × cycle length."""
    segments = {}
    
    for score in companies:
        deal_value = G.nodes[score.company_id].get("deal_value") or 0
        cycle_days = calculate_cycle_days(G, score.company_id)
        segment_id = score.segment or "unclassified"
        
        if segment_id not in segments:
            segments[segment_id] = {"deals": []}
        
        segments[segment_id]["deals"].append({
            "value": deal_value,
            "cycle": cycle_days,
        })
    
    # Calculate segment economics
    for seg_id, data in segments.items():
        deals = data["deals"]
        data["avg_deal_value"] = sum(d["value"] for d in deals) / len(deals)
        data["avg_cycle_days"] = sum(d["cycle"] for d in deals) / len(deals)
        data["deal_velocity"] = data["avg_deal_value"] / max(data["avg_cycle_days"], 1)  # $/day
    
    return segments
```

**Effort:** 2 hours

---

### 4.3 Churn & Retention Analysis

**File:** `icpgraph/analyze.py`

```python
def analyze_retention(G: nx.Graph, companies: list[ICPScore]) -> dict:
    """Identify churn patterns by segment."""
    retention = {}
    
    for score in companies:
        churn_date = G.nodes[score.company_id].get("churn_date")
        close_date = G.nodes[score.company_id].get("close_date")
        segment_id = score.segment or "unclassified"
        
        if segment_id not in retention:
            retention[segment_id] = {"active": 0, "churned": 0}
        
        if churn_date:
            retention[segment_id]["churned"] += 1
        else:
            retention[segment_id]["active"] += 1
    
    # Calculate retention rate
    for seg_id, data in retention.items():
        total = data["active"] + data["churned"]
        data["retention_rate"] = data["active"] / total if total > 0 else 0
        data["churn_rate"] = data["churned"] / total if total > 0 else 0
    
    return retention
```

**Effort:** 2 hours

---

### 4.4 Update Report

**File:** `icpgraph/report.py`

```python
# ADD: Segment economics
lines += [
    "", "## Segment Economics",
    "| Segment | Avg Deal | Avg Cycle | Deal Velocity | Revenue/Day |",
    "| --- | --- | --- | --- | --- |",
]

for seg_id, econ in segment_economics.items():
    revenue_per_day = econ["deal_velocity"]
    lines.append(
        f"| {seg_id} | ${econ['avg_deal_value']:,.0f} | "
        f"{econ['avg_cycle_days']:.0f}d | "
        f"{econ['deal_velocity']:,.0f}/day | ${revenue_per_day:,.0f} |"
    )

# ADD: Retention analysis
lines += [
    "", "## Retention by Segment",
    "| Segment | Active | Churned | Retention Rate |",
    "| --- | --- | --- | --- |",
]

for seg_id, ret in retention.items():
    lines.append(
        f"| {seg_id} | {ret['active']} | {ret['churned']} | "
        f"{ret['retention_rate']:.0%} |"
    )
```

**Effort:** 2 hours

---

### Phase 4 Summary

| Item | Hours |
|------|-------|
| Deal velocity | 2 |
| Segment economics | 2 |
| Retention analysis | 2 |
| Reporting | 2 |

**Phase 4 Total: 8 hours**

**Output:** Sales ops can see which segments are most profitable (value × retention).

---

## Summary Timeline

| Phase | Focus | Duration | Hours |
|-------|-------|----------|-------|
| **Phase 1** | Firmographics + LTV | Week 1 | 20 |
| **Phase 2** | Decision-maker roles | Week 2 | 15 |
| **Phase 3** | Geography + Compliance | Week 3 | 13 |
| **Phase 4** | Deal velocity + Economics | Week 4 | 8 |

**Total: 56 hours (~7 days FTE, ~1.5 weeks paced)**

---

## Work Stream: Parallel Execution

Can run in parallel:
- Phase 1 + Phase 2: Independent node types & extraction
- Phase 3 + Phase 4: Can start after Phase 1 core is done

**Recommended:** Phases 1→2 parallel for 1 week, then 3→4 parallel for 1 week.

---

## File Impact Map

```
validate.py     (Phase 1, 2, 3)  — Add node types, relations
detect.py       (Phase 1, 2, 3)  — Add CSV keywords, normalization
extract.py      (Phase 1, 2, 3)  — Parse new fields, create nodes
score.py        (Phase 1, 2, 3, 4) — Add scoring components
analyze.py      (Phase 2, 3, 4)  — Add analysis functions
report.py       (Phase 1, 2, 3, 4) — Add report sections
export.py       (None)           — No changes needed
serve.py        (Phase 1, 2, 3, 4) — New query endpoints
__main__.py     (None)           — No changes needed
tests/          (All phases)     — New tests per phase

NEW FILES:
tests/test_icp_install.py       — Already created
tests/test_score_v2.py          — Phase 1 tests
tests/test_decision_makers.py   — Phase 2 tests
tests/test_compliance.py        — Phase 3 tests
tests/test_economics.py         — Phase 4 tests
```

---

## Backward Compatibility

**All changes are backward compatible:**

1. New fields in Company node are optional
2. New node types only created if data present
3. Existing scoring still works (quality score is additive)
4. CSV without new columns still parses
5. Old graph.json files still load and score

**Migration:** No schema migration needed. Gradual adoption as users add new columns.

---

## Testing Strategy

Per phase:
- Unit tests for each new function
- Integration tests for full pipeline
- Sample data tests (synthetic + real)
- Backward compatibility tests (old CSV format still works)

**Coverage target:** 90%+ on new code

---

## Documentation Updates

1. **USE-ME.md** — Update examples with firmographics
2. **LIVE_TEST_GUIDE.md** — Add real data examples with new columns
3. **README.md** — Update feature list
4. **SCHEMA.md** — Document all node types and relations (NEW)
5. **API.md** — Document new analysis functions (NEW)

---

## Risk Mitigation

| Risk | Mitigation |
|------|-----------|
| Breaking changes | Backward compat tests, feature flags |
| Performance regression | Profile before/after, optimize hot paths |
| Data quality issues | Normalization + confidence tags |
| Scope creep | Strict phase boundaries, no changes mid-phase |
| Incomplete features | Comprehensive tests before phase complete |

---

## Success Metrics

**After Phase 1:** LTV-based ICP score correlates 80%+ with actual customer revenue
**After Phase 2:** Sales team uses role-specific playbooks
**After Phase 3:** Compliance-focused customers properly scored
**After Phase 4:** Segment economics visible (profit = deal size × retention - cost)

---

## Checklist

### Pre-Implementation
- [ ] Review plan with team
- [ ] Set up feature branches (phase1, phase2, phase3, phase4)
- [ ] Create test fixtures (synthetic + real sample data)
- [ ] Assign owners per phase

### Phase 1
- [ ] validate.py changes ✓
- [ ] detect.py enhancements ✓
- [ ] extract.py CSV parsing ✓
- [ ] score.py LTV + quality ✓
- [ ] report.py new sections ✓
- [ ] tests/test_score_v2.py ✓
- [ ] Run full test suite ✓
- [ ] Live test with real data ✓
- [ ] Update USE-ME.md with examples ✓

### Phase 2
- [ ] validate.py decision-maker types ✓
- [ ] detect.py role extraction ✓
- [ ] extract.py decision-maker nodes ✓
- [ ] analyze.py committee analysis ✓
- [ ] report.py playbooks ✓
- [ ] tests/test_decision_makers.py ✓
- [ ] Live test ✓

### Phase 3
- [ ] Schema changes ✓
- [ ] Compliance detection ✓
- [ ] Data residency mapping ✓
- [ ] Compliance fit scoring ✓
- [ ] Geographic analysis ✓
- [ ] tests/test_compliance.py ✓
- [ ] Live test ✓

### Phase 4
- [ ] Deal velocity tracking ✓
- [ ] Segment economics ✓
- [ ] Retention analysis ✓
- [ ] Report sections ✓
- [ ] tests/test_economics.py ✓
- [ ] Live test ✓

### Post-Implementation
- [ ] Full regression test suite
- [ ] Performance benchmarks
- [ ] Documentation complete
- [ ] README updated
- [ ] Changelog updated
- [ ] Version bump (0.5.0)
- [ ] Release notes

---

## Done

All features specified with:
- ✅ File-by-file changes
- ✅ Function signatures with examples
- ✅ Testing approach per phase
- ✅ Backward compatibility
- ✅ Timeline (56 hours)
- ✅ Implementation checklist

Ready to start Phase 1?
