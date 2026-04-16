"""Tests for Phase 2: Decision-Maker Roles"""
from pathlib import Path
import networkx as nx
from icpgraph.detect import classify_buying_role, extract_decision_makers_from_title
from icpgraph.extract import parse_crm_csv
from icpgraph.validate import validate_extraction
from icpgraph.analyze import analyze_buying_committee, analyze_pain_by_role


def test_classify_buying_role_technical_evaluator():
    """Test classification of technical roles"""
    assert classify_buying_role("CTO") == "Technical Evaluator"
    assert classify_buying_role("VP Engineering") == "Technical Evaluator"
    assert classify_buying_role("Solutions Architect") == "Technical Evaluator"
    assert classify_buying_role("DevOps Lead") == "Technical Evaluator"


def test_classify_buying_role_economic_buyer():
    """Test classification of financial roles"""
    assert classify_buying_role("CFO") == "Economic Buyer"
    assert classify_buying_role("VP Finance") == "Economic Buyer"
    assert classify_buying_role("Procurement Manager") == "Economic Buyer"
    assert classify_buying_role("Controller") == "Economic Buyer"


def test_classify_buying_role_executive_sponsor():
    """Test classification of executive roles"""
    assert classify_buying_role("CEO") == "Executive Sponsor"
    assert classify_buying_role("Chief Operating Officer") == "Executive Sponsor"
    assert classify_buying_role("President") == "Executive Sponsor"


def test_classify_buying_role_blocker():
    """Test classification of blocker roles"""
    assert classify_buying_role("Compliance Officer") == "Blocker"
    assert classify_buying_role("Chief Legal Officer") == "Blocker"
    assert classify_buying_role("CISO") == "Blocker"
    assert classify_buying_role("Security Officer") == "Blocker"


def test_classify_buying_role_user():
    """Test classification of user/implementer roles"""
    assert classify_buying_role("Product Manager") == "User"
    assert classify_buying_role("Manager") == "User"
    assert classify_buying_role("Operations Manager") == "User"


def test_extract_decision_makers_from_title_simple():
    """Test extraction from simple formats"""
    result = extract_decision_makers_from_title("John Smith, VP Engineering")
    assert len(result) > 0
    assert any(role == "Technical Evaluator" for _, role in result)


def test_extract_decision_makers_from_title_parentheses():
    """Test extraction from parentheses format"""
    result = extract_decision_makers_from_title("Sarah Chen (CTO)")
    assert len(result) > 0
    assert any(role == "Technical Evaluator" for _, role in result)


def test_extract_decision_makers_multiple():
    """Test extraction of multiple decision makers"""
    result = extract_decision_makers_from_title("John (VP Engineering), Sarah (CFO)")
    assert len(result) >= 2
    roles = {role for _, role in result}
    assert "Technical Evaluator" in roles
    assert "Economic Buyer" in roles


def test_parse_crm_csv_extracts_decision_makers(tmp_path):
    """Test that CSV parsing creates DecisionMaker nodes"""
    path = tmp_path / "accounts.csv"
    path.write_text(
        "company,decision_maker,pain,feature\n"
        "Acme,John Smith (CTO),Scaling,API\n"
    )
    result = parse_crm_csv(path)
    node_types = {node["node_type"] for node in result["nodes"]}
    assert "DecisionMaker" in node_types
    assert "BuyingRole" in node_types


def test_parse_crm_csv_creates_decision_maker_edges(tmp_path):
    """Test that CSV parsing creates decision-maker relationships"""
    path = tmp_path / "accounts.csv"
    path.write_text(
        "company,decision_maker\n"
        "Acme,Sarah (VP Finance)\n"
    )
    result = parse_crm_csv(path)
    relations = {edge["relation"] for edge in result["edges"]}
    assert "includes_decision_maker" in relations
    assert "has_buying_role" in relations


def test_analyze_buying_committee_empty():
    """Test buying committee analysis with no decision makers"""
    G = nx.MultiDiGraph()
    G.add_node("company_test", node_type="Company", label="Test Corp")

    committee = analyze_buying_committee(G, "company_test")
    assert committee["committee_size"] == 0
    assert committee["complexity"] == "Simple"
    assert not committee["has_blocker"]


def test_analyze_buying_committee_single_role():
    """Test buying committee with single decision maker"""
    G = nx.MultiDiGraph()
    G.add_node("company_test", node_type="Company", label="Test Corp")
    G.add_node("dm_john", node_type="DecisionMaker", label="John Smith")
    G.add_node("role_cto", node_type="BuyingRole", label="Technical Evaluator")

    G.add_edge("company_test", "dm_john", relation="includes_decision_maker")
    G.add_edge("dm_john", "role_cto", relation="has_buying_role")

    committee = analyze_buying_committee(G, "company_test")
    assert committee["committee_size"] == 1
    assert committee["complexity"] == "Simple"
    assert "Technical Evaluator" in committee["roles"]


def test_analyze_buying_committee_multiple_roles():
    """Test buying committee with multiple decision makers"""
    G = nx.MultiDiGraph()
    G.add_node("company_test", node_type="Company", label="Test Corp")

    # Add Technical Evaluator
    G.add_node("dm_john", node_type="DecisionMaker", label="John Smith")
    G.add_node("role_tech", node_type="BuyingRole", label="Technical Evaluator")
    G.add_edge("company_test", "dm_john", relation="includes_decision_maker")
    G.add_edge("dm_john", "role_tech", relation="has_buying_role")

    # Add Economic Buyer
    G.add_node("dm_sarah", node_type="DecisionMaker", label="Sarah Chen")
    G.add_node("role_finance", node_type="BuyingRole", label="Economic Buyer")
    G.add_edge("company_test", "dm_sarah", relation="includes_decision_maker")
    G.add_edge("dm_sarah", "role_finance", relation="has_buying_role")

    committee = analyze_buying_committee(G, "company_test")
    assert committee["committee_size"] == 2
    assert committee["complexity"] == "Moderate"
    assert "Technical Evaluator" in committee["roles"]
    assert "Economic Buyer" in committee["roles"]


def test_analyze_buying_committee_with_blocker():
    """Test that blocker detection works"""
    G = nx.MultiDiGraph()
    G.add_node("company_test", node_type="Company", label="Test Corp")

    # Add Blocker
    G.add_node("dm_legal", node_type="DecisionMaker", label="Legal Team")
    G.add_node("role_blocker", node_type="BuyingRole", label="Blocker")
    G.add_edge("company_test", "dm_legal", relation="includes_decision_maker")
    G.add_edge("dm_legal", "role_blocker", relation="has_buying_role")

    committee = analyze_buying_committee(G, "company_test")
    assert committee["has_blocker"]
    assert "Blocker" in committee["roles"]


def test_analyze_pain_by_role(tmp_path):
    """Test pain point mapping by role"""
    # Create graph with decision makers and pain points
    G = nx.MultiDiGraph()
    company_id = "company_acme"
    G.add_node(company_id, node_type="Company", label="Acme")

    # Add decision maker
    G.add_node("dm_john", node_type="DecisionMaker", label="John Smith")
    G.add_node("role_tech", node_type="BuyingRole", label="Technical Evaluator")
    G.add_edge(company_id, "dm_john", relation="includes_decision_maker")
    G.add_edge("dm_john", "role_tech", relation="has_buying_role")

    # Add pain points
    G.add_node("pain_scaling", node_type="PainPoint", label="Scaling Issues")
    G.add_node("pain_integration", node_type="PainPoint", label="Integration Complexity")
    G.add_edge(company_id, "pain_scaling", relation="has_pain_point")
    G.add_edge(company_id, "pain_integration", relation="has_pain_point")

    pain_map = analyze_pain_by_role(G, company_id)
    assert "Technical Evaluator" in pain_map
    assert "Scaling Issues" in pain_map["Technical Evaluator"]
    assert "Integration Complexity" in pain_map["Technical Evaluator"]


def test_phase2_integration_csv_to_graph(tmp_path):
    """Full integration test: CSV → extraction → validation → analysis"""
    csv_path = tmp_path / "companies_phase2.csv"
    csv_path.write_text(
        "company,decision_maker,pain,feature\n"
        "Acme Corp,John Smith (CTO) and Sarah Chen (CFO),Integration,Multi-DB\n"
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

    # Find company and analyze
    company_nodes = [n for n, d in G.nodes(data=True) if d.get("node_type") == "Company"]
    assert len(company_nodes) > 0

    company_id = company_nodes[0]
    committee = analyze_buying_committee(G, company_id)
    assert committee["committee_size"] > 0  # Should have extracted at least one decision maker
