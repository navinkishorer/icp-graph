from icpgraph.extract import extract, parse_crm_csv


def test_parse_crm_csv_builds_icp_nodes_and_edges(tmp_path):
    path = tmp_path / "accounts.csv"
    path.write_text(
        "company,industry,segment,role,pain,feature,trigger,objection,competitor,integration,deal_stage\n"
        "Acme,SaaS,Mid-market,CTO,Scaling,API,Budget approved,Security review,LegacyCo,Salesforce,won\n"
    )
    result = parse_crm_csv(path)
    node_types = {node["node_type"] for node in result["nodes"]}
    relations = {edge["relation"] for edge in result["edges"]}
    assert "Company" in node_types
    assert "PainPoint" in node_types
    assert "Feature" in node_types
    assert "has_pain_point" in relations
    assert "requires_feature" in relations


def test_extract_routes_crm_csv_into_icp_parser(tmp_path):
    path = tmp_path / "accounts.csv"
    path.write_text("company,industry,deal_stage,pain\nAcme,SaaS,won,Scaling\n")
    result = extract([path], cache_root=tmp_path)
    assert any(node.get("node_type") == "Company" for node in result["nodes"])
    assert any(edge.get("relation") == "has_pain_point" for edge in result["edges"])


# Phase 1: Firmographics extraction tests

def test_parse_crm_csv_extracts_company_size(tmp_path):
    path = tmp_path / "accounts.csv"
    path.write_text("company,company_size,deal_stage\nAcme,Enterprise,won\nSmallCo,Startup,lost\n")
    result = parse_crm_csv(path)
    node_types = {node["node_type"] for node in result["nodes"]}
    node_labels = {node["label"] for node in result["nodes"]}
    assert "CompanySize" in node_types
    assert "Enterprise" in node_labels or "Startup" in node_labels


def test_parse_crm_csv_extracts_revenue_range(tmp_path):
    path = tmp_path / "accounts.csv"
    path.write_text("company,revenue,deal_stage\nAcme,$50000000,won\n")
    result = parse_crm_csv(path)
    node_types = {node["node_type"] for node in result["nodes"]}
    node_labels = {node["label"] for node in result["nodes"]}
    assert "RevenueRange" in node_types
    assert "$50M-100M" in node_labels


def test_parse_crm_csv_extracts_geographic_region(tmp_path):
    path = tmp_path / "accounts.csv"
    path.write_text("company,country,deal_stage\nAcme,United Kingdom,won\n")
    result = parse_crm_csv(path)
    node_types = {node["node_type"] for node in result["nodes"]}
    node_labels = {node["label"] for node in result["nodes"]}
    assert "GeographicRegion" in node_types
    assert "EMEA" in node_labels


def test_parse_crm_csv_creates_has_company_size_edge(tmp_path):
    path = tmp_path / "accounts.csv"
    path.write_text("company,company_size\nAcme,100 employees\n")
    result = parse_crm_csv(path)
    relations = {edge["relation"] for edge in result["edges"]}
    assert "has_company_size" in relations


def test_parse_crm_csv_stores_deal_value_on_company(tmp_path):
    path = tmp_path / "accounts.csv"
    path.write_text("company,deal_value\nAcme,$100000\n")
    result = parse_crm_csv(path)
    acme_node = next((n for n in result["nodes"] if n.get("label") == "Acme"), None)
    assert acme_node is not None
    assert acme_node.get("deal_value") == 100000.0


def test_extract_routes_survey_json_into_buying_signals(tmp_path):
    path = tmp_path / "survey.json"
    path.write_text(
        '{"responses":[{"company":"Acme","nps":9,"feedback":"Audit trails and Snowflake sync were excellent."}]}'
    )
    result = extract([path], cache_root=tmp_path)
    node_types = {node.get("node_type") for node in result["nodes"] if node.get("node_type")}
    relations = {edge.get("relation") for edge in result["edges"]}
    assert "Company" in node_types
    assert "BuyingSignal" in node_types
    assert "Feature" in node_types
    assert "influences_buy" in relations


def test_extract_routes_transcript_text_into_icp_entities(tmp_path):
    path = tmp_path / "call.txt"
    path.write_text(
        "Customer: Legacy ETL jobs fail during month-end close.\n"
        "Prospect: Budget planning is next week.\n"
        "Customer: Role-based access and audit trails are non-negotiable.\n"
    )
    result = extract([path], cache_root=tmp_path)
    node_types = {node.get("node_type") for node in result["nodes"] if node.get("node_type")}
    relations = {edge.get("relation") for edge in result["edges"]}
    assert "PainPoint" in node_types
    assert "Feature" in node_types
    assert "Trigger" in node_types
    assert "reported_in" in relations


def test_extract_routes_customer_document_into_company_specific_signals(tmp_path):
    path = tmp_path / "security_notes.md"
    path.write_text(
        "# Security Notes\n"
        "- Prospect: BlueRiver Insurance\n"
        "- Required standards: GDPR and SOC2\n"
        "- Blocking concern: audit evidence collection is too manual\n"
        "- Desired capability: fine-grained access control\n"
    )
    result = extract([path], cache_root=tmp_path)
    node_types = {node.get("node_type") for node in result["nodes"] if node.get("node_type")}
    labels = {node.get("label") for node in result["nodes"]}
    assert "Company" in node_types
    assert "RegulatoryRequirement" in node_types
    assert "PainPoint" in node_types
    assert "Feature" in node_types
    assert "BlueRiver Insurance" in labels


def test_transcript_speaker_label_does_not_become_company(tmp_path):
    path = tmp_path / "call.txt"
    path.write_text(
        "Prospect: The CTO mentioned that role-based access and audit trails are non-negotiable.\n"
    )
    result = extract([path], cache_root=tmp_path)
    company_labels = {node.get("label") for node in result["nodes"] if node.get("node_type") == "Company"}
    assert "The CTO mentioned that role-based access and audit trails are non-negotiable" not in company_labels
