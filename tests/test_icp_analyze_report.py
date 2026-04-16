import networkx as nx

from icpgraph.analyze import anchor_nodes, hidden_correlations, suggest_icp_questions
from icpgraph.report import generate
from icpgraph.score import feature_segment_matrix, score_all_companies, score_segments


def _make_graph() -> nx.MultiDiGraph:
    G = nx.MultiDiGraph()
    for company_id, label, outcome in [
        ("company_acme", "Acme", "won"),
        ("company_beta", "Beta", "lost"),
        ("company_gamma", "Gamma", None),
    ]:
        G.add_node(company_id, label=label, node_type="Company", deal_outcome=outcome)
    for node_id, label, node_type, weight in [
        ("pain_scale", "Scaling", "PainPoint", 0.9),
        ("pain_ops", "Ops burden", "PainPoint", 0.8),
        ("feature_api", "API", "Feature", 0.8),
        ("feature_sync", "Sync", "Feature", 0.7),
        ("use_rollout", "Rollout", "UseCase", 0.7),
        ("use_visibility", "Visibility", "UseCase", 0.6),
        ("segment_mid", "Mid-market", "Segment", 0.6),
        ("segment_ent", "Enterprise", "Segment", 0.7),
        ("trigger_budget", "Budget approved", "Trigger", 0.6),
        ("objection_sec", "Security review", "Objection", 0.5),
    ]:
        G.add_node(node_id, label=label, node_type=node_type, icp_weight=weight)

    G.add_edge("company_acme", "pain_scale", relation="has_pain_point", confidence="EXTRACTED")
    G.add_edge("company_acme", "feature_api", relation="requires_feature", confidence="EXTRACTED")
    G.add_edge("company_acme", "use_rollout", relation="validates_fit", confidence="INFERRED")
    G.add_edge("use_rollout", "feature_sync", relation="requires_feature", confidence="EXTRACTED")
    G.add_edge("trigger_budget", "company_acme", relation="triggers_evaluation", confidence="EXTRACTED")
    G.add_edge("company_acme", "segment_mid", relation="belongs_to_segment", confidence="EXTRACTED")

    G.add_edge("company_beta", "pain_scale", relation="has_pain_point", confidence="EXTRACTED")
    G.add_edge("company_beta", "feature_api", relation="requires_feature", confidence="EXTRACTED")
    G.add_edge("objection_sec", "company_beta", relation="blocks_adoption", confidence="AMBIGUOUS")
    G.add_edge("company_beta", "segment_ent", relation="belongs_to_segment", confidence="EXTRACTED")

    G.add_edge("company_gamma", "pain_ops", relation="has_pain_point", confidence="INFERRED")
    G.add_edge("company_gamma", "use_visibility", relation="validates_fit", confidence="INFERRED")
    G.add_edge("company_gamma", "segment_ent", relation="belongs_to_segment", confidence="EXTRACTED")
    return G


def test_anchor_nodes_prefers_icp_signal_types():
    anchors = anchor_nodes(_make_graph(), top_n=5)
    assert anchors
    assert all(anchor["node_type"] in {"PainPoint", "UseCase"} for anchor in anchors)


def test_hidden_correlations_finds_cross_segment_pain_and_feature_ambiguity():
    G = _make_graph()
    scores = score_all_companies(G, write_cache=False)
    correlations = hidden_correlations(G, {0: ["company_acme"], 1: ["company_beta", "company_gamma"]}, scores)
    assert any(item["type"] == "cross_segment_pain" for item in correlations)
    assert any(item["type"] == "feature_ambiguity" for item in correlations)


def test_suggest_icp_questions_surfaces_score_gaps():
    G = _make_graph()
    scores = score_all_companies(G, write_cache=False)
    questions = suggest_icp_questions(
        G,
        {0: ["company_acme"], 1: ["company_beta", "company_gamma"]},
        {0: "Mid-market", 1: "Enterprise"},
        scores,
    )
    assert questions
    assert any(question["type"] in {"pain_without_feature", "high_score_ambiguity"} for question in questions)


def test_icp_report_contains_icp_sections():
    G = _make_graph()
    communities = {
        0: ["company_acme", "pain_scale", "feature_api", "use_rollout", "segment_mid"],
        1: ["company_beta", "company_gamma", "pain_ops", "feature_sync", "use_visibility", "segment_ent", "trigger_budget", "objection_sec"],
    }
    cohesion = {0: 0.5, 1: 0.4}
    labels = {0: "Mid-market", 1: "Enterprise"}
    company_scores = score_all_companies(G, write_cache=False)
    segment_scores = score_segments(G, communities, company_scores)
    matrix = feature_segment_matrix(G, communities, labels)
    correlations = hidden_correlations(G, communities, company_scores)
    questions = suggest_icp_questions(G, communities, labels, company_scores)
    detection = {"files": {"crm_export": ["accounts.csv"], "transcript": ["calls.txt"], "survey": ["survey.json"], "document": ["notes.md"]}}
    report = generate(
        G,
        communities,
        cohesion,
        labels,
        None,
        None,
        detection,
        {"input": 0, "output": 0},
        "./icp",
        company_scores=company_scores,
        segment_scores=segment_scores,
        feature_matrix=matrix,
        hidden_correlation_list=correlations,
        icp_questions=questions,
    )
    assert "# ICP Report" in report
    assert "## ICP Score Summary" in report
    assert "## Segment Heatmap" in report
    assert "## Feature-Segment Fit Matrix" in report
