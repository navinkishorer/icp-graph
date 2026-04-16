#!/usr/bin/env python3
"""Synthetic ICP database test with scoring engine."""

import json
import sys
from pathlib import Path

import networkx as nx

sys.path.insert(0, str(Path(__file__).parent))

from icpgraph import score, validate


def build_synthetic_graph() -> nx.Graph:
    """Build test graph: 3 companies, 2 segments, pain/feature/competitor structure."""
    G = nx.Graph()

    # Segments
    G.add_node("seg_enterprise", node_type="Segment", label="Enterprise", icp_weight=0.9, evidence_count=15)
    G.add_node("seg_smb", node_type="Segment", label="SMB", icp_weight=0.7, evidence_count=8)

    # Companies
    G.add_node("acme", node_type="Company", label="Acme Corp", icp_weight=1.0, evidence_count=25, deal_outcome="won")
    G.add_node("tech_startup", node_type="Company", label="TechStartup Inc", icp_weight=1.0, evidence_count=12, deal_outcome="lost")
    G.add_node("local_shop", node_type="Company", label="Local Shop Ltd", icp_weight=1.0, evidence_count=5)

    # Link companies to segments
    G.add_edge("acme", "seg_enterprise", relation="belongs_to_segment", confidence="EXTRACTED", source_file="test")
    G.add_edge("tech_startup", "seg_enterprise", relation="belongs_to_segment", confidence="EXTRACTED", source_file="test")
    G.add_edge("local_shop", "seg_smb", relation="belongs_to_segment", confidence="EXTRACTED", source_file="test")

    # Pain Points
    G.add_node("pain_scaling", node_type="PainPoint", label="Can't scale infrastructure", icp_weight=0.95, evidence_count=10)
    G.add_node("pain_integration", node_type="PainPoint", label="Legacy system integration", icp_weight=0.85, evidence_count=8)
    G.add_node("pain_cost", node_type="PainPoint", label="High infrastructure costs", icp_weight=0.8, evidence_count=6)
    G.add_node("pain_security", node_type="PainPoint", label="Security compliance", icp_weight=0.9, evidence_count=7)

    # Link pain points to companies
    G.add_edge("acme", "pain_scaling", relation="has_pain_point", confidence="EXTRACTED", source_file="test")
    G.add_edge("acme", "pain_integration", relation="has_pain_point", confidence="INFERRED", source_file="test")
    G.add_edge("acme", "pain_security", relation="has_pain_point", confidence="EXTRACTED", source_file="test")

    G.add_edge("tech_startup", "pain_scaling", relation="has_pain_point", confidence="EXTRACTED", source_file="test")
    G.add_edge("tech_startup", "pain_cost", relation="has_pain_point", confidence="INFERRED", source_file="test")

    G.add_edge("local_shop", "pain_cost", relation="has_pain_point", confidence="EXTRACTED", source_file="test")

    # Features
    G.add_node("feat_autoscale", node_type="Feature", label="Auto-scaling", icp_weight=0.95, evidence_count=12)
    G.add_node("feat_multi_db", node_type="Feature", label="Multi-DB support", icp_weight=0.88, evidence_count=9)
    G.add_node("feat_rbac", node_type="Feature", label="RBAC & compliance", icp_weight=0.92, evidence_count=11)
    G.add_node("feat_pricing", node_type="Feature", label="Usage-based pricing", icp_weight=0.8, evidence_count=7)

    # Link pain points to features they require
    G.add_edge("pain_scaling", "feat_autoscale", relation="requires_feature", confidence="EXTRACTED", source_file="test")
    G.add_edge("pain_integration", "feat_multi_db", relation="requires_feature", confidence="EXTRACTED", source_file="test")
    G.add_edge("pain_security", "feat_rbac", relation="requires_feature", confidence="EXTRACTED", source_file="test")
    G.add_edge("pain_cost", "feat_pricing", relation="requires_feature", confidence="EXTRACTED", source_file="test")

    # Link companies to features (direct consumption)
    G.add_edge("acme", "feat_autoscale", relation="requires_feature", confidence="INFERRED", source_file="test")
    G.add_edge("acme", "feat_rbac", relation="requires_feature", confidence="EXTRACTED", source_file="test")

    G.add_edge("tech_startup", "feat_autoscale", relation="requires_feature", confidence="EXTRACTED", source_file="test")
    G.add_edge("tech_startup", "feat_pricing", relation="requires_feature", confidence="INFERRED", source_file="test")

    G.add_edge("local_shop", "feat_pricing", relation="requires_feature", confidence="EXTRACTED", source_file="test")

    # Use Cases
    G.add_node("uc_cloud_migration", node_type="UseCase", label="Cloud migration", icp_weight=0.9, evidence_count=8)
    G.add_node("uc_saas_build", node_type="UseCase", label="SaaS platform build", icp_weight=0.88, evidence_count=10)

    # Link use cases to features
    G.add_edge("uc_cloud_migration", "feat_autoscale", relation="validates_fit", confidence="EXTRACTED", source_file="test")
    G.add_edge("uc_cloud_migration", "feat_multi_db", relation="validates_fit", confidence="INFERRED", source_file="test")
    G.add_edge("uc_saas_build", "feat_autoscale", relation="validates_fit", confidence="EXTRACTED", source_file="test")
    G.add_edge("uc_saas_build", "feat_rbac", relation="validates_fit", confidence="EXTRACTED", source_file="test")

    # Link companies to use cases
    G.add_edge("acme", "uc_cloud_migration", relation="validates_fit", confidence="EXTRACTED", source_file="test")
    G.add_edge("acme", "uc_saas_build", relation="validates_fit", confidence="INFERRED", source_file="test")

    G.add_edge("tech_startup", "uc_saas_build", relation="validates_fit", confidence="EXTRACTED", source_file="test")

    # Competitors
    G.add_node("comp_aws", node_type="Competitor", label="AWS", icp_weight=0.8, evidence_count=5)
    G.add_node("comp_azure", node_type="Competitor", label="Azure", icp_weight=0.75, evidence_count=4)

    # Link competitors to companies
    G.add_edge("acme", "comp_aws", relation="competes_with", confidence="EXTRACTED", source_file="test")
    G.add_edge("tech_startup", "comp_azure", relation="competes_with", confidence="INFERRED", source_file="test")

    # Triggers
    G.add_node("trig_budget_planning", node_type="Trigger", label="Budget planning cycle", icp_weight=0.85, evidence_count=6)
    G.add_node("trig_compliance_audit", node_type="Trigger", label="Compliance audit", icp_weight=0.9, evidence_count=7)

    # Link triggers to companies
    G.add_edge("acme", "trig_budget_planning", relation="triggers_evaluation", confidence="EXTRACTED", source_file="test")
    G.add_edge("acme", "trig_compliance_audit", relation="triggers_evaluation", confidence="EXTRACTED", source_file="test")

    G.add_edge("tech_startup", "trig_budget_planning", relation="triggers_evaluation", confidence="INFERRED", source_file="test")

    # Objections
    G.add_node("obj_vendor_lock", node_type="Objection", label="Vendor lock-in", icp_weight=0.7, evidence_count=4)
    G.add_node("obj_training", node_type="Objection", label="Training overhead", icp_weight=0.65, evidence_count=3)

    # Link objections to companies
    G.add_edge("tech_startup", "obj_vendor_lock", relation="blocks_adoption", confidence="EXTRACTED", source_file="test")
    G.add_edge("local_shop", "obj_training", relation="blocks_adoption", confidence="INFERRED", source_file="test")

    return G


def test_scoring():
    """Run ICP scoring on synthetic graph."""
    print("=" * 60)
    print("SYNTHETIC ICP DATABASE TEST")
    print("=" * 60)

    G = build_synthetic_graph()
    print(f"\n✓ Built synthetic graph with {len(G.nodes)} nodes, {len(G.edges)} edges\n")

    # Validate sample extraction (just show it can be extracted to JSON)
    extraction = {
        "nodes": [
            {
                "id": node_id,
                "label": G.nodes[node_id].get("label", node_id),
                "node_type": G.nodes[node_id].get("node_type"),
                "source_file": "test",
                "icp_weight": G.nodes[node_id].get("icp_weight"),
                "evidence_count": G.nodes[node_id].get("evidence_count"),
            }
            for node_id in G.nodes
        ],
        "edges": [
            {
                "source": u,
                "target": v,
                "relation": G[u][v].get("relation", "related_to"),
                "confidence": G[u][v].get("confidence", "INFERRED"),
                "source_file": "test",
            }
            for u, v in G.edges
        ],
    }

    errors = validate.validate_extraction(extraction)
    if errors:
        print(f"❌ Validation errors: {errors}")
        return False
    print("✓ Extraction JSON validates against schema\n")

    # Score all companies
    print("SCORING COMPANIES")
    print("-" * 60)
    scores = score.score_all_companies(G, write_cache=False)

    for rank, s in enumerate(scores, 1):
        print(f"\n{rank}. {s.label} (ID: {s.company_id})")
        print(f"   ICP Score:  {s.icp_score:.4f}")
        print(f"   ├─ Pain Score:     {s.pain_score:.4f} (35% weight)")
        print(f"   ├─ Feature Score:  {s.feature_score:.4f} (30% weight)")
        print(f"   ├─ Context Score:  {s.context_score:.4f} (20% weight)")
        print(f"   └─ Coverage Score: {s.coverage_score:.4f} (15% weight)")
        print(f"   Evidence: {s.evidence_count} signals")
        print(f"   Pain Points: {', '.join(s.pain_points) if s.pain_points else '(none)'}")
        print(f"   Features: {', '.join(s.features[:3]) + ('...' if len(s.features) > 3 else '')}")
        print(f"   Use Cases: {', '.join(s.use_cases) if s.use_cases else '(none)'}")
        if s.deal_outcome:
            print(f"   Deal Outcome: {s.deal_outcome.upper()}")
        if s.segment:
            print(f"   Segment: {s.segment}")
        print(f"   Confidence: {s.confidence_breakdown}")

    # Segment scores
    print("\n\nSEGMENT ANALYSIS")
    print("-" * 60)
    communities = {
        0: ["acme", "tech_startup"],  # Enterprise
        1: ["local_shop"],  # SMB
    }
    community_labels = {0: "Enterprise", 1: "SMB"}

    segment_scores = score.score_segments(G, communities, scores)
    for seg_id, seg_data in sorted(segment_scores.items()):
        label = community_labels.get(seg_id, f"Segment {seg_id}")
        print(f"\n{label}:")
        print(f"  Weighted ICP Score: {seg_data['score']:.4f}")
        print(f"  Companies: {seg_data['companies']} (Won: {seg_data['won']}, Lost: {seg_data['lost']})")
        if seg_data['top_pain_points']:
            print(f"  Pain Points: {', '.join(seg_data['top_pain_points'][:3])}")
        if seg_data['top_features']:
            print(f"  Features: {', '.join(seg_data['top_features'][:3])}")

    # Feature-Segment Matrix
    print("\n\nFEATURE-SEGMENT MATRIX")
    print("-" * 60)
    matrix_data = score.feature_segment_matrix(G, communities, community_labels)
    print(f"\nSegments: {', '.join(matrix_data['segments'])}")
    print("\nFeature demand by segment:")
    for feature, segment_counts in sorted(matrix_data['matrix'].items()):
        counts_str = " | ".join(f"{seg}: {count}" for seg, count in sorted(segment_counts.items()))
        print(f"  {feature}: {counts_str}")

    print("\n" + "=" * 60)
    print("✓ SYNTHETIC TEST PASSED")
    print("=" * 60)
    return True


if __name__ == "__main__":
    success = test_scoring()
    sys.exit(0 if success else 1)
