"""Tests for Phase 3: Geography & Regulatory Requirements"""
from pathlib import Path
import networkx as nx
from icpgraph.detect import (
    detect_regulatory_requirements,
    infer_regulatory_by_industry,
    infer_data_residency,
)
from icpgraph.extract import parse_crm_csv
from icpgraph.validate import validate_extraction
from icpgraph.analyze import analyze_compliance_fit, analyze_geographic_segments


# Phase 3: Regulatory Detection Tests

def test_detect_regulatory_gdpr():
    """Test GDPR detection"""
    assert "GDPR" in detect_regulatory_requirements("Must be GDPR compliant")
    assert "GDPR" in detect_regulatory_requirements("EU data protection required")
    assert "GDPR" in detect_regulatory_requirements("General Data Protection Regulation")


def test_detect_regulatory_hipaa():
    """Test HIPAA detection"""
    assert "HIPAA" in detect_regulatory_requirements("HIPAA covered entity")
    assert "HIPAA" in detect_regulatory_requirements("Protected health information")
    assert "HIPAA" in detect_regulatory_requirements("Health insurance portability")


def test_detect_regulatory_soc2():
    """Test SOC2 detection"""
    assert "SOC2" in detect_regulatory_requirements("SOC2 Type II required")
    assert "SOC2" in detect_regulatory_requirements("Service Organization Control")
    assert "SOC2" in detect_regulatory_requirements("SOC 2 compliance")


def test_detect_regulatory_pci():
    """Test PCI-DSS detection"""
    assert "PCI-DSS" in detect_regulatory_requirements("PCI-DSS compliant")
    assert "PCI-DSS" in detect_regulatory_requirements("Payment card industry standard")
    assert "PCI-DSS" in detect_regulatory_requirements("Payment data handling")


def test_detect_regulatory_iso27001():
    """Test ISO27001 detection"""
    assert "ISO27001" in detect_regulatory_requirements("ISO27001 certification")
    assert "ISO27001" in detect_regulatory_requirements("ISO 27001 standard")
    assert "ISO27001" in detect_regulatory_requirements("Information security management")


def test_detect_regulatory_ccpa():
    """Test CCPA detection"""
    assert "CCPA" in detect_regulatory_requirements("CCPA compliance")
    assert "CCPA" in detect_regulatory_requirements("California consumer privacy")
    assert "CCPA" in detect_regulatory_requirements("California privacy rights")


def test_detect_regulatory_multiple():
    """Test detection of multiple standards"""
    result = detect_regulatory_requirements("Must be GDPR and SOC2 compliant")
    assert "GDPR" in result
    assert "SOC2" in result


def test_detect_regulatory_case_insensitive():
    """Test case insensitivity"""
    assert "GDPR" in detect_regulatory_requirements("gdpr")
    assert "SOC2" in detect_regulatory_requirements("soc2")


# Phase 3: Industry-Based Inference Tests

def test_infer_regulatory_finance():
    """Test regulatory inference for finance"""
    result = infer_regulatory_by_industry("Finance")
    assert "SOC2" in result
    assert "PCI-DSS" in result
    assert "GDPR" in result


def test_infer_regulatory_healthcare():
    """Test regulatory inference for healthcare"""
    result = infer_regulatory_by_industry("Healthcare")
    assert "HIPAA" in result
    assert "SOC2" in result
    assert "GDPR" in result


def test_infer_regulatory_saas():
    """Test regulatory inference for SaaS"""
    result = infer_regulatory_by_industry("SaaS")
    assert "SOC2" in result
    assert "GDPR" in result


def test_infer_regulatory_generic():
    """Test that all industries get GDPR"""
    result = infer_regulatory_by_industry("Unknown Industry")
    assert "GDPR" in result


# Phase 3: Data Residency Tests

def test_infer_data_residency_eu():
    """Test EU residency detection"""
    assert infer_data_residency("EMEA") == "EU"
    assert infer_data_residency("EU") == "EU"
    assert infer_data_residency("France") == "EU"
    assert infer_data_residency("Germany") == "EU"


def test_infer_data_residency_us():
    """Test US residency detection"""
    assert infer_data_residency("North America") == "US"
    assert infer_data_residency("USA") == "US"
    assert infer_data_residency("United States") == "US"


def test_infer_data_residency_canada():
    """Test Canada residency detection"""
    assert infer_data_residency("Canada") == "CA"
    assert infer_data_residency("CA") == "CA"


def test_infer_data_residency_apac():
    """Test APAC residency detection"""
    assert infer_data_residency("APAC") == "AU"
    assert infer_data_residency("Australia") == "AU"


def test_infer_data_residency_latam():
    """Test LATAM residency detection"""
    assert infer_data_residency("LATAM") == "LATAM"
    assert infer_data_residency("Brazil") == "LATAM"


# Phase 3: CSV Extraction Tests

def test_parse_crm_csv_extracts_regulatory_requirements(tmp_path):
    """Test CSV parsing creates RegulatoryRequirement nodes"""
    path = tmp_path / "accounts.csv"
    path.write_text(
        "company,industry,compliance,pain,feature\n"
        "Acme,Finance,GDPR and SOC2,Legacy integration,Multi-DB\n"
    )
    result = parse_crm_csv(path)
    node_types = {node["node_type"] for node in result["nodes"]}
    assert "RegulatoryRequirement" in node_types


def test_parse_crm_csv_infers_regulatory_from_industry(tmp_path):
    """Test that regulatory requirements are inferred from industry"""
    path = tmp_path / "accounts.csv"
    path.write_text("company,industry\nAcme,Healthcare\n")
    result = parse_crm_csv(path)

    # Should have inferred HIPAA, SOC2, GDPR for Healthcare
    node_types = {node["node_type"] for node in result["nodes"]}
    assert "RegulatoryRequirement" in node_types


def test_parse_crm_csv_extracts_data_residency(tmp_path):
    """Test CSV parsing creates DataResidency nodes"""
    path = tmp_path / "accounts.csv"
    path.write_text("company,region\nAcme,EMEA\n")
    result = parse_crm_csv(path)
    node_types = {node["node_type"] for node in result["nodes"]}
    assert "DataResidency" in node_types


def test_parse_crm_csv_creates_regulatory_edges(tmp_path):
    """Test that CSV parsing creates regulatory relationships"""
    path = tmp_path / "accounts.csv"
    path.write_text("company,compliance\nAcme,SOC2 required\n")
    result = parse_crm_csv(path)
    relations = {edge["relation"] for edge in result["edges"]}
    assert "requires_compliance" in relations


# Phase 3: Analysis Tests

def test_analyze_compliance_fit_all_met():
    """Test compliance analysis when all requirements are met"""
    G = nx.MultiDiGraph()
    G.add_node("company_test", node_type="Company", label="Test Corp")
    G.add_node("req_soc2", node_type="RegulatoryRequirement", label="SOC2")
    G.add_edge("company_test", "req_soc2", relation="requires_compliance")

    compliance = analyze_compliance_fit(G, "company_test", ["SOC2", "GDPR"])
    assert compliance["is_compliant"]
    assert compliance["coverage"] == 1.0
    assert len(compliance["gaps"]) == 0


def test_analyze_compliance_fit_partial():
    """Test compliance analysis when some requirements are missing"""
    G = nx.MultiDiGraph()
    G.add_node("company_test", node_type="Company", label="Test Corp")
    G.add_node("req_soc2", node_type="RegulatoryRequirement", label="SOC2")
    G.add_node("req_hipaa", node_type="RegulatoryRequirement", label="HIPAA")
    G.add_edge("company_test", "req_soc2", relation="requires_compliance")
    G.add_edge("company_test", "req_hipaa", relation="requires_compliance")

    compliance = analyze_compliance_fit(G, "company_test", ["SOC2"])
    assert not compliance["is_compliant"]
    assert "HIPAA" in compliance["gaps"]
    assert compliance["coverage"] == 0.5


def test_analyze_compliance_fit_none():
    """Test compliance analysis with no requirements"""
    G = nx.MultiDiGraph()
    G.add_node("company_test", node_type="Company", label="Test Corp")

    compliance = analyze_compliance_fit(G, "company_test")
    assert compliance["is_compliant"]
    assert len(compliance["requirements"]) == 0


def test_analyze_geographic_segments(tmp_path):
    """Test geographic segmentation analysis"""
    # Create graph with companies from different regions
    G = nx.MultiDiGraph()

    # EU company
    G.add_node("company_eu", node_type="Company", label="Acme EU", geographic_region="EMEA", data_residency="EU")
    G.add_node("req_gdpr", node_type="RegulatoryRequirement", label="GDPR")
    G.add_edge("company_eu", "req_gdpr", relation="requires_compliance")

    # US company
    G.add_node("company_us", node_type="Company", label="Tech US", geographic_region="North America", data_residency="US")

    # Run analysis
    geo_analysis = analyze_geographic_segments(G, {})

    assert "EU" in geo_analysis["by_region"] or "EMEA" in geo_analysis["by_region"]
    assert "North America" in geo_analysis["by_region"] or "US" in geo_analysis["residencies"]


def test_analyze_geographic_segments_residency_counts(tmp_path):
    """Test residency counts in geographic analysis"""
    G = nx.MultiDiGraph()
    G.add_node("company_eu1", node_type="Company", label="EU1", data_residency="EU")
    G.add_node("company_eu2", node_type="Company", label="EU2", data_residency="EU")
    G.add_node("company_us", node_type="Company", label="US1", data_residency="US")

    geo_analysis = analyze_geographic_segments(G, {})

    assert geo_analysis["residencies"]["EU"] == 2
    assert geo_analysis["residencies"]["US"] == 1


# Phase 3: Integration Tests

def test_phase3_integration_csv_to_graph(tmp_path):
    """Full integration test: CSV → extraction → validation → analysis"""
    csv_path = tmp_path / "companies_phase3.csv"
    csv_path.write_text(
        "company,industry,region,compliance,pain,feature\n"
        "Acme Bank,Finance,EMEA,GDPR and SOC2,Integration,Multi-DB\n"
        "HealthCare Inc,Healthcare,North America,,Scaling,Cloud-native\n"
    )

    # Extract
    result = parse_crm_csv(csv_path)
    errors = validate_extraction(result)
    assert len(errors) == 0

    # Build graph
    G = nx.MultiDiGraph()
    for node in result["nodes"]:
        G.add_node(node["id"], **{k: v for k, v in node.items() if k != "id"})
    for edge in result["edges"]:
        G.add_edge(edge["source"], edge["target"], relation=edge["relation"])

    # Verify Phase 3 nodes were created
    node_types = {n.get("node_type") for _, n in G.nodes(data=True)}
    assert "RegulatoryRequirement" in node_types
    assert "DataResidency" in node_types

    # Analyze compliance
    company_nodes = [n for n, d in G.nodes(data=True) if d.get("node_type") == "Company"]
    for cid in company_nodes:
        compliance = analyze_compliance_fit(G, cid)
        assert "coverage" in compliance
        assert "requirements" in compliance
