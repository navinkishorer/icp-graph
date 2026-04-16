import networkx as nx

from icpgraph.serve import _score_company_payload, _segment_heatmap_payload


def _make_graph() -> tuple[nx.MultiDiGraph, dict[int, list[str]]]:
    G = nx.MultiDiGraph()
    G.add_node("company_acme", label="Acme", node_type="Company", deal_outcome="won", community=0)
    G.add_node("company_beta", label="Beta", node_type="Company", deal_outcome="lost", community=1)
    G.add_node("pain_scale", label="Scaling", node_type="PainPoint", icp_weight=0.9, community=0)
    G.add_node("feature_api", label="API", node_type="Feature", icp_weight=0.8, community=0)
    G.add_node("segment_mid", label="Mid-market", node_type="Segment", community=0)
    G.add_node("objection_sec", label="Security review", node_type="Objection", community=1)

    G.add_edge("company_acme", "pain_scale", relation="has_pain_point", confidence="EXTRACTED")
    G.add_edge("company_acme", "feature_api", relation="requires_feature", confidence="EXTRACTED")
    G.add_edge("company_acme", "segment_mid", relation="belongs_to_segment", confidence="EXTRACTED")
    G.add_edge("objection_sec", "company_beta", relation="blocks_adoption", confidence="AMBIGUOUS")
    communities = {0: ["company_acme", "pain_scale", "feature_api", "segment_mid"], 1: ["company_beta", "objection_sec"]}
    return G, communities


def test_score_company_payload_returns_score_breakdown():
    G, _ = _make_graph()
    payload = _score_company_payload(G, "Acme")
    assert payload is not None
    assert payload["company_id"] == "company_acme"
    assert payload["icp_score"] >= 0.0
    assert "Scaling" in payload["pain_points"]


def test_segment_heatmap_payload_returns_segment_summary():
    G, communities = _make_graph()
    payload = _segment_heatmap_payload(G, communities)
    assert "0" in payload
    assert payload["0"]["companies"] == 1
    assert "_feature_matrix" in payload
