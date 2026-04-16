# validate extraction JSON against the icpgraph schema before graph assembly
from __future__ import annotations

VALID_FILE_TYPES = {"code", "document", "paper", "image", "rationale"}
VALID_CONFIDENCES = {"EXTRACTED", "INFERRED", "AMBIGUOUS"}
CORE_ICP_NODE_TYPES = {
    "Company",
    "Persona",
    "PainPoint",
    "UseCase",
    "Feature",
    "Integration",
    "Competitor",
    "Industry",
    "BuyingSignal",
    "Objection",
    "Trigger",
    "Segment",
    # Phase 1: Firmographics & LTV
    "CompanySize",
    "RevenueRange",
    "CompanyAge",
    "GeographicRegion",
    # Phase 2: Decision-Maker Roles
    "DecisionMaker",
    "BuyingRole",
    # Phase 3: Geography & Regulatory
    "RegulatoryRequirement",
    "DataResidency",
}
VALID_NODE_TYPES = VALID_FILE_TYPES | CORE_ICP_NODE_TYPES
VALID_ICP_RELATIONS = {
    "has_pain_point",
    "requires_feature",
    "competes_with",
    "belongs_to_segment",
    "influences_buy",
    "blocks_adoption",
    "correlates_with",
    "triggers_evaluation",
    "validates_fit",
    "reported_in",
    "part_of_integration",
    # Phase 1: Firmographics & LTV
    "has_company_size",
    "has_revenue_range",
    "has_company_age",
    "has_geographic_region",
    # Phase 2: Decision-Maker Roles
    "includes_decision_maker",
    "has_buying_role",
    "influences_decision",
    # Phase 3: Geography & Regulatory
    "requires_compliance",
    "requires_data_residency",
    "has_regulatory_requirement",
}
REQUIRED_NODE_FIELDS = {"id", "label", "source_file"}
REQUIRED_EDGE_FIELDS = {"source", "target", "relation", "confidence", "source_file"}


def validate_extraction(data: dict) -> list[str]:
    """
    Validate an extraction JSON dict against the icpgraph schema.
    Returns a list of error strings - empty list means valid.
    """
    if not isinstance(data, dict):
        return ["Extraction must be a JSON object"]

    errors: list[str] = []

    # Nodes
    if "nodes" not in data:
        errors.append("Missing required key 'nodes'")
    elif not isinstance(data["nodes"], list):
        errors.append("'nodes' must be a list")
    else:
        for i, node in enumerate(data["nodes"]):
            if not isinstance(node, dict):
                errors.append(f"Node {i} must be an object")
                continue
            for field in REQUIRED_NODE_FIELDS:
                if field not in node:
                    errors.append(f"Node {i} (id={node.get('id', '?')!r}) missing required field '{field}'")
            node_type = node.get("node_type")
            if node_type is not None and node_type not in VALID_NODE_TYPES:
                errors.append(
                    f"Node {i} (id={node.get('id', '?')!r}) has invalid node_type "
                    f"'{node_type}' - must be one of {sorted(VALID_NODE_TYPES)}"
                )
            is_icp_node = node_type in CORE_ICP_NODE_TYPES
            if not is_icp_node and "file_type" not in node:
                errors.append(
                    f"Node {i} (id={node.get('id', '?')!r}) missing required field 'file_type' "
                    "for non-ICP nodes"
                )
            if "file_type" in node and node["file_type"] not in VALID_FILE_TYPES:
                errors.append(
                    f"Node {i} (id={node.get('id', '?')!r}) has invalid file_type "
                    f"'{node['file_type']}' - must be one of {sorted(VALID_FILE_TYPES)}"
                )

    # Edges - accept "links" (NetworkX <= 3.1) as fallback for "edges"
    edge_list = data.get("edges") if "edges" in data else data.get("links")
    if edge_list is None:
        errors.append("Missing required key 'edges'")
    elif not isinstance(edge_list, list):
        errors.append("'edges' must be a list")
    else:
        node_ids = {n["id"] for n in data.get("nodes", []) if isinstance(n, dict) and "id" in n}
        for i, edge in enumerate(edge_list):
            if not isinstance(edge, dict):
                errors.append(f"Edge {i} must be an object")
                continue
            for field in REQUIRED_EDGE_FIELDS:
                if field not in edge:
                    errors.append(f"Edge {i} missing required field '{field}'")
            if "confidence" in edge and edge["confidence"] not in VALID_CONFIDENCES:
                errors.append(
                    f"Edge {i} has invalid confidence '{edge['confidence']}' "
                    f"- must be one of {sorted(VALID_CONFIDENCES)}"
                )
            if "source" in edge and node_ids and edge["source"] not in node_ids:
                errors.append(f"Edge {i} source '{edge['source']}' does not match any node id")
            if "target" in edge and node_ids and edge["target"] not in node_ids:
                errors.append(f"Edge {i} target '{edge['target']}' does not match any node id")

    return errors


def assert_valid(data: dict) -> None:
    """Raise ValueError with all errors if extraction is invalid."""
    errors = validate_extraction(data)
    if errors:
        msg = f"Extraction JSON has {len(errors)} error(s):\n" + "\n".join(f"  • {e}" for e in errors)
        raise ValueError(msg)
