from icpgraph.validate import validate_extraction


def test_icp_node_type_allows_missing_file_type():
    data = {
        "nodes": [
            {"id": "company_acme", "label": "Acme", "node_type": "Company", "source_file": "crm.csv"},
            {"id": "pain_scaling", "label": "Scaling", "node_type": "PainPoint", "source_file": "call.txt"},
        ],
        "edges": [
            {
                "source": "company_acme",
                "target": "pain_scaling",
                "relation": "has_pain_point",
                "confidence": "EXTRACTED",
                "source_file": "call.txt",
            }
        ],
    }
    assert validate_extraction(data) == []


def test_non_icp_node_still_requires_file_type():
    data = {
        "nodes": [{"id": "doc1", "label": "Doc", "source_file": "readme.md"}],
        "edges": [],
    }
    errors = validate_extraction(data)
    assert any("file_type" in error for error in errors)


def test_invalid_icp_node_type_is_rejected():
    data = {
        "nodes": [{"id": "x", "label": "X", "node_type": "UnknownThing", "source_file": "crm.csv"}],
        "edges": [],
    }
    errors = validate_extraction(data)
    assert any("invalid node_type" in error for error in errors)
