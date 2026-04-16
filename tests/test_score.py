import json

import networkx as nx

from icpgraph.score import feature_segment_matrix, score_all_companies, score_company, score_segments


def _make_graph() -> nx.MultiDiGraph:
    G = nx.MultiDiGraph()
    G.add_node("company_acme", label="Acme", node_type="Company", deal_outcome="won")
    G.add_node("company_beta", label="Beta", node_type="Company", deal_outcome="lost")
    G.add_node("pain_scale", label="Scaling", node_type="PainPoint", icp_weight=0.9)
    G.add_node("pain_ops", label="Ops burden", node_type="PainPoint", icp_weight=0.7)
    G.add_node("feature_api", label="API", node_type="Feature", icp_weight=0.8)
    G.add_node("feature_sync", label="Sync", node_type="Feature", icp_weight=0.6)
    G.add_node("use_multi", label="Multi-team rollout", node_type="UseCase")
    G.add_node("trigger_eval", label="Budget approved", node_type="Trigger")
    G.add_node("objection_sec", label="Security review", node_type="Objection")
    G.add_node("segment_mid", label="Mid-market", node_type="Segment")

    G.add_edge("company_acme", "pain_scale", confidence="EXTRACTED", relation="has_pain_point")
    G.add_edge("company_acme", "feature_api", confidence="EXTRACTED", relation="requires_feature")
    G.add_edge("company_acme", "use_multi", confidence="INFERRED", relation="validates_fit")
    G.add_edge("use_multi", "feature_sync", confidence="EXTRACTED", relation="requires_feature")
    G.add_edge("company_acme", "trigger_eval", confidence="EXTRACTED", relation="triggers_evaluation")
    G.add_edge("company_acme", "segment_mid", confidence="EXTRACTED", relation="belongs_to_segment")

    G.add_edge("company_beta", "pain_ops", confidence="INFERRED", relation="has_pain_point")
    G.add_edge("company_beta", "objection_sec", confidence="EXTRACTED", relation="blocks_adoption")
    G.add_edge("company_beta", "segment_mid", confidence="EXTRACTED", relation="belongs_to_segment")
    return G


def test_score_company_returns_bounded_scores():
    score = score_company(_make_graph(), "company_acme")
    assert 0.0 <= score.icp_score <= 1.0
    assert score.deal_outcome == "won"
    assert "Scaling" in score.pain_points


def test_score_all_companies_sorts_descending_and_writes_cache(tmp_path):
    scores = score_all_companies(_make_graph(), root=tmp_path)
    assert [score.company_id for score in scores] == ["company_acme", "company_beta"]
    cache_path = tmp_path / "icp-out" / ".icpgraph_scores.json"
    assert cache_path.exists()
    payload = json.loads(cache_path.read_text())
    assert payload[0]["company_id"] == "company_acme"


def test_score_segments_aggregates_company_scores():
    G = _make_graph()
    scores = score_all_companies(G, write_cache=False)
    segments = score_segments(G, {0: ["company_acme", "company_beta"]}, scores)
    assert segments[0]["companies"] == 2
    assert segments[0]["won"] == 1
    assert "API" in segments[0]["top_features"]


def test_feature_segment_matrix_counts_company_feature_links():
    G = _make_graph()
    matrix = feature_segment_matrix(G, {0: ["company_acme", "company_beta"]}, {0: "Mid-market"})
    assert matrix["matrix"]["API"]["Mid-market"] == 1


# Phase 1: Lifetime Value and Quality Scoring Tests

def test_calculate_ltv_with_deal_value():
    from icpgraph.score import calculate_ltv
    G = nx.MultiDiGraph()
    G.add_node("company_test", node_type="Company", deal_value=100_000)
    ltv = calculate_ltv(G, "company_test")
    assert ltv is not None
    assert ltv > 0
    assert ltv == 100_000  # 1 year default


def test_calculate_ltv_with_support_cost():
    from icpgraph.score import calculate_ltv
    G = nx.MultiDiGraph()
    G.add_node("company_test", node_type="Company", deal_value=100_000, support_cost=20_000)
    ltv = calculate_ltv(G, "company_test")
    assert ltv == 80_000  # 100k - 20k


def test_calculate_ltv_returns_none_without_deal_value():
    from icpgraph.score import calculate_ltv
    G = nx.MultiDiGraph()
    G.add_node("company_test", node_type="Company")
    ltv = calculate_ltv(G, "company_test")
    assert ltv is None


def test_quality_score_with_nps():
    from icpgraph.score import quality_score
    G = nx.MultiDiGraph()
    G.add_node("company_test", node_type="Company", nps_score=8.0, deal_value=100_000)
    score = quality_score(G, "company_test")
    assert 0.0 <= score <= 1.0


def test_quality_score_with_ltv():
    from icpgraph.score import quality_score
    G = nx.MultiDiGraph()
    G.add_node("company_high_value", node_type="Company", deal_value=500_000)
    G.add_node("company_low_value", node_type="Company", deal_value=10_000)
    # High LTV company should score higher
    score_high = quality_score(G, "company_high_value", ["company_high_value", "company_low_value"])
    score_low = quality_score(G, "company_low_value", ["company_high_value", "company_low_value"])
    assert score_high > score_low


def test_quality_score_combines_ltv_and_nps():
    from icpgraph.score import quality_score
    G = nx.MultiDiGraph()
    # Company with good LTV and good NPS
    G.add_node("company_good", node_type="Company", deal_value=100_000, nps_score=9.0)
    score_good = quality_score(G, "company_good", ["company_good"])
    # Company with poor NPS
    G.add_node("company_poor_nps", node_type="Company", deal_value=100_000, nps_score=2.0)
    score_poor = quality_score(G, "company_poor_nps", ["company_good", "company_poor_nps"])
    assert score_good > score_poor
