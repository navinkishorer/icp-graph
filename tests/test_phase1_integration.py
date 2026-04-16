"""Integration test for Phase 1: Firmographics & LTV Tracking"""
from pathlib import Path
import networkx as nx
from icpgraph.detect import classify_customer_file, FileType
from icpgraph.extract import parse_crm_csv
from icpgraph.score import score_company, calculate_ltv, quality_score
from icpgraph.validate import validate_extraction


def test_phase1_end_to_end_flow(tmp_path):
    """Test complete Phase 1 flow: detect → extract → validate → score"""
    # Create sample CSV with Phase 1 data
    csv_path = tmp_path / "companies_phase1.csv"
    csv_path.write_text(
        "company,industry,company_size,revenue,region,deal_value,support_cost,nps_score,pain,feature,deal_stage\n"
        "Acme Bank,Finance,Enterprise,$500M,EMEA,$200000,$15000,8.5,Legacy integration,Multi-DB connectors,won\n"
        "CloudNative Inc,SaaS,Mid-Market,$50M,North America,$150000,$10000,9.0,Real-time data sync,Fast replication,won\n"
        "TechStartup Labs,SaaS,Startup,$5M,APAC,$50000,,7,Scaling infrastructure,Cloud-native architecture,lost\n"
    )

    # Step 1: Detect file type
    file_type = classify_customer_file(csv_path)
    assert file_type == FileType.CRM_EXPORT

    # Step 2: Extract from CSV
    result = parse_crm_csv(csv_path)
    assert "nodes" in result
    assert "edges" in result
    assert len(result["nodes"]) > 0
    assert len(result["edges"]) > 0

    # Step 3: Validate extraction
    errors = validate_extraction(result)
    assert len(errors) == 0, f"Validation errors: {errors}"

    # Step 4: Verify Phase 1 nodes were created
    node_types = {node["node_type"] for node in result["nodes"]}
    assert "Company" in node_types
    assert "CompanySize" in node_types  # Phase 1
    assert "RevenueRange" in node_types  # Phase 1
    assert "GeographicRegion" in node_types  # Phase 1
    assert "PainPoint" in node_types
    assert "Feature" in node_types

    # Step 5: Verify Phase 1 edges were created
    relations = {edge["relation"] for edge in result["edges"]}
    assert "has_company_size" in relations  # Phase 1
    assert "has_revenue_range" in relations  # Phase 1
    assert "has_geographic_region" in relations  # Phase 1
    assert "has_pain_point" in relations
    assert "requires_feature" in relations

    # Step 6: Verify Phase 1 attributes on Company nodes
    acme_node = next(n for n in result["nodes"] if n.get("label") == "Acme Bank")
    assert acme_node.get("company_size") == "Enterprise"
    assert acme_node.get("revenue_range") == "$100M+"  # $500M → $100M+
    assert acme_node.get("geographic_region") == "EMEA"
    assert acme_node.get("deal_value") == 200000.0
    assert acme_node.get("support_cost") == 15000.0
    assert acme_node.get("nps_score") == 8.5
    assert acme_node.get("deal_outcome") == "won"


def test_phase1_ltv_calculation_in_graph(tmp_path):
    """Test LTV calculation functions on a graph with Phase 1 data"""
    # Create graph with Phase 1 data
    G = nx.MultiDiGraph()
    G.add_node("company_acme", node_type="Company", label="Acme", deal_value=200000, support_cost=15000)
    G.add_node("company_tech", node_type="Company", label="TechStartup", deal_value=50000)  # No support cost

    # Calculate LTVs
    ltv_acme = calculate_ltv(G, "company_acme")
    ltv_tech = calculate_ltv(G, "company_tech")

    assert ltv_acme == 185000.0  # 200k - 15k
    assert ltv_tech == 50000.0  # 50k - 0

    # Calculate quality scores
    quality_acme = quality_score(G, "company_acme", ["company_acme", "company_tech"])
    quality_tech = quality_score(G, "company_tech", ["company_acme", "company_tech"])

    assert 0.0 <= quality_acme <= 1.0
    assert 0.0 <= quality_tech <= 1.0
    assert quality_acme > quality_tech  # Higher LTV should score higher


def test_phase1_firmographics_segmentation(tmp_path):
    """Test that Phase 1 enables segmentation by firmographics"""
    csv_path = tmp_path / "companies.csv"
    csv_path.write_text(
        "company,company_size,revenue,region\n"
        "Enterprise Corp,Enterprise,$500M,EMEA\n"
        "Startup Inc,Startup,$1M,North America\n"
        "Midmarket Ltd,Mid-Market,$50M,APAC\n"
    )

    result = parse_crm_csv(csv_path)

    # Extract company size distribution
    company_size_nodes = {n["label"]: n for n in result["nodes"] if n["node_type"] == "CompanySize"}
    assert "Enterprise" in company_size_nodes
    assert "Startup" in company_size_nodes
    assert "Mid-Market" in company_size_nodes

    # Extract revenue range distribution
    revenue_nodes = {n["label"]: n for n in result["nodes"] if n["node_type"] == "RevenueRange"}
    assert "$50M-100M" in revenue_nodes  # 500M range
    assert "$1M-10M" in revenue_nodes

    # Extract geographic distribution
    region_nodes = {n["label"]: n for n in result["nodes"] if n["node_type"] == "GeographicRegion"}
    assert "EMEA" in region_nodes
    assert "North America" in region_nodes
    assert "APAC" in region_nodes


def test_phase1_missing_data_handling(tmp_path):
    """Test that Phase 1 gracefully handles missing Phase 1 data"""
    # CSV with only required columns, no Phase 1 data
    csv_path = tmp_path / "legacy.csv"
    csv_path.write_text("company,pain,feature\nAcme,Scaling,API\n")

    result = parse_crm_csv(csv_path)

    # Should still parse successfully
    assert len(result["nodes"]) > 0
    assert len(result["edges"]) > 0

    # Phase 1 nodes should not be present
    node_types = {n["node_type"] for n in result["nodes"]}
    assert "Company" in node_types
    assert "CompanySize" not in node_types  # No firmographic data


def test_phase1_backward_compatibility(tmp_path):
    """Test that existing scoring still works with Phase 1 infrastructure"""
    csv_path = tmp_path / "mixed.csv"
    csv_path.write_text(
        "company,company_size,pain,feature,deal_stage\n"
        "Acme,Enterprise,Integration,Multi-DB,won\n"
    )

    result = parse_crm_csv(csv_path)
    errors = validate_extraction(result)
    assert len(errors) == 0

    # Build a graph and score
    G = nx.MultiDiGraph()
    for node in result["nodes"]:
        G.add_node(node["id"], **{k: v for k, v in node.items() if k != "id"})
    for edge in result["edges"]:
        G.add_edge(edge["source"], edge["target"], relation=edge["relation"], confidence=edge.get("confidence", "EXTRACTED"))

    company_ids = [n for n, d in G.nodes(data=True) if d.get("node_type") == "Company"]
    assert len(company_ids) > 0

    # Score should work as before
    score = score_company(G, company_ids[0])
    assert 0.0 <= score.icp_score <= 1.0
    assert score.deal_outcome == "won"
