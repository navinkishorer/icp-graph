from __future__ import annotations

from dataclasses import asdict, dataclass
import json
from pathlib import Path
from statistics import fmean

import networkx as nx


DEFAULT_WEIGHTS = {
    "pain": 0.35,
    "feature": 0.30,
    "context": 0.20,
    "coverage": 0.15,
    # Phase 1: Quality weight (currently not used in main formula)
    "quality": 0.00,
}

CONFIDENCE_WEIGHTS = {
    "EXTRACTED": 1.0,
    "INFERRED": 0.7,
    "AMBIGUOUS": 0.3,
}

COMPANY_NODE_TYPE = "Company"
PAIN_NODE_TYPE = "PainPoint"
FEATURE_NODE_TYPE = "Feature"
USE_CASE_NODE_TYPE = "UseCase"
COMPETITOR_NODE_TYPE = "Competitor"
TRIGGER_NODE_TYPE = "Trigger"
OBJECTION_NODE_TYPE = "Objection"
SEGMENT_NODE_TYPE = "Segment"


@dataclass
class ICPScore:
    company_id: str
    label: str
    icp_score: float
    pain_score: float
    feature_score: float
    context_score: float
    coverage_score: float
    pain_points: list[str]
    features: list[str]
    use_cases: list[str]
    competitors: list[str]
    triggers: list[str]
    objections: list[str]
    evidence_count: int
    segment: str | None
    deal_outcome: str | None
    confidence_breakdown: dict[str, int]


def _iter_edge_dicts(G: nx.Graph, source: str, target: str) -> list[dict]:
    raw = G.get_edge_data(source, target, default={})
    if isinstance(G, (nx.MultiGraph, nx.MultiDiGraph)):
        return [edge_data for edge_data in raw.values() if isinstance(edge_data, dict)]
    if isinstance(raw, dict):
        return [raw]
    return []


def _neighbors_by_type(G: nx.Graph, node_id: str, node_type: str) -> list[str]:
    matches: list[str] = []
    for neighbor in G.neighbors(node_id):
        if G.nodes[neighbor].get("node_type") == node_type:
            matches.append(neighbor)
    return matches


def _best_edge_weight(G: nx.Graph, source: str, target: str) -> float:
    weights = []
    for edge_data in _iter_edge_dicts(G, source, target):
        confidence = edge_data.get("confidence", "INFERRED")
        weights.append(CONFIDENCE_WEIGHTS.get(confidence, 0.5))
    return max(weights, default=0.0)


def _label_list(G: nx.Graph, node_ids: list[str]) -> list[str]:
    return [G.nodes[node_id].get("label", node_id) for node_id in node_ids]


def _clamp(value: float) -> float:
    return max(0.0, min(value, 1.0))


def _extract_deal_outcome(node_data: dict) -> str | None:
    outcome = node_data.get("deal_outcome") or node_data.get("outcome") or node_data.get("status")
    if outcome is None:
        return None
    lowered = str(outcome).strip().lower()
    if lowered in {"won", "lost"}:
        return lowered
    return None


def _confidence_breakdown(G: nx.Graph, company_id: str, neighbor_ids: list[str]) -> dict[str, int]:
    breakdown = {key: 0 for key in CONFIDENCE_WEIGHTS}
    for neighbor_id in neighbor_ids:
        for edge_data in _iter_edge_dicts(G, company_id, neighbor_id):
            confidence = edge_data.get("confidence")
            if confidence in breakdown:
                breakdown[confidence] += 1
    return breakdown


def score_company(G: nx.Graph, company_id: str, weights: dict[str, float] | None = None) -> ICPScore:
    weights = {**DEFAULT_WEIGHTS, **(weights or {})}
    node_data = G.nodes[company_id]
    if node_data.get("node_type") != COMPANY_NODE_TYPE:
        raise ValueError(f"Node {company_id!r} is not a {COMPANY_NODE_TYPE}")

    pain_points = _neighbors_by_type(G, company_id, PAIN_NODE_TYPE)
    features = _neighbors_by_type(G, company_id, FEATURE_NODE_TYPE)
    use_cases = _neighbors_by_type(G, company_id, USE_CASE_NODE_TYPE)
    competitors = _neighbors_by_type(G, company_id, COMPETITOR_NODE_TYPE)
    triggers = _neighbors_by_type(G, company_id, TRIGGER_NODE_TYPE)
    objections = _neighbors_by_type(G, company_id, OBJECTION_NODE_TYPE)
    segments = _neighbors_by_type(G, company_id, SEGMENT_NODE_TYPE)

    pain_contrib = sum(
        _best_edge_weight(G, company_id, pain_id) * G.nodes[pain_id].get("icp_weight", 0.5)
        for pain_id in pain_points
    )
    pain_score = _clamp(pain_contrib / 5.0)

    direct_feature_contrib = sum(
        _best_edge_weight(G, company_id, feature_id) * G.nodes[feature_id].get("icp_weight", 0.5)
        for feature_id in features
    ) / 2.5

    use_case_feature_contrib = 0.0
    inferred_feature_ids: set[str] = set()
    for use_case_id in use_cases:
        use_case_weight = _best_edge_weight(G, company_id, use_case_id)
        for candidate in G.neighbors(use_case_id):
            if G.nodes[candidate].get("node_type") != FEATURE_NODE_TYPE:
                continue
            inferred_feature_ids.add(candidate)
            feature_weight = _best_edge_weight(G, use_case_id, candidate)
            use_case_feature_contrib += (
                min(use_case_weight, feature_weight) * G.nodes[candidate].get("icp_weight", 0.5)
            )
    deal_outcome = _extract_deal_outcome(node_data)
    won_bonus = 0.2 if deal_outcome == "won" else 0.0
    feature_score = _clamp(direct_feature_contrib + (use_case_feature_contrib / 1.5) + won_bonus)

    trigger_bonus = sum(_best_edge_weight(G, company_id, trigger_id) for trigger_id in triggers)
    competitor_signal = sum(_best_edge_weight(G, company_id, competitor_id) for competitor_id in competitors)
    objection_penalty = sum(_best_edge_weight(G, company_id, objection_id) * 0.35 for objection_id in objections)
    context_score = _clamp((trigger_bonus * 0.4) + (competitor_signal * 0.6) - objection_penalty)

    coverage_score = _clamp(sum(_best_edge_weight(G, company_id, use_case_id) for use_case_id in use_cases) / 3.0)

    icp_score = _clamp(
        (weights["pain"] * pain_score)
        + (weights["feature"] * feature_score)
        + (weights["context"] * context_score)
        + (weights["coverage"] * coverage_score)
    )

    all_neighbors = pain_points + features + use_cases + competitors + triggers + objections
    confidence_breakdown = _confidence_breakdown(G, company_id, all_neighbors)
    evidence_count = int(node_data.get("evidence_count") or 0)
    if evidence_count <= 0:
        evidence_count = sum(confidence_breakdown.values())

    feature_labels = _label_list(G, list(dict.fromkeys(features + sorted(inferred_feature_ids))))
    segment_label = G.nodes[segments[0]].get("label", segments[0]) if segments else None
    return ICPScore(
        company_id=company_id,
        label=node_data.get("label", company_id),
        icp_score=round(icp_score, 4),
        pain_score=round(pain_score, 4),
        feature_score=round(feature_score, 4),
        context_score=round(context_score, 4),
        coverage_score=round(coverage_score, 4),
        pain_points=_label_list(G, pain_points),
        features=feature_labels,
        use_cases=_label_list(G, use_cases),
        competitors=_label_list(G, competitors),
        triggers=_label_list(G, triggers),
        objections=_label_list(G, objections),
        evidence_count=evidence_count,
        segment=segment_label,
        deal_outcome=deal_outcome,
        confidence_breakdown=confidence_breakdown,
    )


def score_all_companies(
    G: nx.Graph,
    weights: dict[str, float] | None = None,
    root: str | Path = ".",
    write_cache: bool = True,
) -> list[ICPScore]:
    scores = [
        score_company(G, node_id, weights=weights)
        for node_id, data in G.nodes(data=True)
        if data.get("node_type") == COMPANY_NODE_TYPE
    ]
    scores.sort(key=lambda item: (-item.icp_score, item.label.lower(), item.company_id))
    if write_cache:
        out_dir = Path(root) / "icp-out"
        out_dir.mkdir(parents=True, exist_ok=True)
        cache_path = out_dir / ".icpgraph_scores.json"
        cache_path.write_text(json.dumps([asdict(score) for score in scores], indent=2), encoding="utf-8")
    return scores


def score_segments(
    G: nx.Graph,
    communities: dict[int, list[str]],
    company_scores: list[ICPScore],
) -> dict[int, dict]:
    score_map = {score.company_id: score for score in company_scores}
    result: dict[int, dict] = {}
    for community_id, node_ids in communities.items():
        community_company_scores = [score_map[node_id] for node_id in node_ids if node_id in score_map]
        if not community_company_scores:
            continue
        total_evidence = sum(max(score.evidence_count, 1) for score in community_company_scores)
        weighted_mean = sum(score.icp_score * max(score.evidence_count, 1) for score in community_company_scores) / total_evidence
        result[community_id] = {
            "score": round(weighted_mean, 4),
            "companies": len(community_company_scores),
            "won": sum(1 for score in community_company_scores if score.deal_outcome == "won"),
            "lost": sum(1 for score in community_company_scores if score.deal_outcome == "lost"),
            "top_pain_points": sorted(
                {
                    pain_point
                    for score in community_company_scores
                    for pain_point in score.pain_points
                }
            ),
            "top_features": sorted(
                {
                    feature
                    for score in community_company_scores
                    for feature in score.features
                }
            ),
        }
    return result


def feature_segment_matrix(
    G: nx.Graph,
    communities: dict[int, list[str]],
    community_labels: dict[int, str],
) -> dict:
    matrix: dict[str, dict[str, int]] = {}
    for community_id, node_ids in communities.items():
        segment_label = community_labels.get(community_id, f"segment_{community_id}")
        companies = [node_id for node_id in node_ids if G.nodes[node_id].get("node_type") == COMPANY_NODE_TYPE]
        for company_id in companies:
            feature_ids = _neighbors_by_type(G, company_id, FEATURE_NODE_TYPE)
            for feature_id in feature_ids:
                feature_label = G.nodes[feature_id].get("label", feature_id)
                matrix.setdefault(feature_label, {})
                matrix[feature_label][segment_label] = matrix[feature_label].get(segment_label, 0) + 1
    return {
        "segments": [community_labels.get(cid, f"segment_{cid}") for cid in communities],
        "matrix": matrix,
    }


# Phase 1: Lifetime Value and Quality Scoring

def calculate_ltv(G: nx.Graph, company_id: str) -> float | None:
    """
    Calculate estimated Lifetime Value for a company.

    LTV = (contract_value × years_active) - support_cost

    Returns the calculated LTV in dollars, or None if insufficient data.
    """
    node_data = G.nodes[company_id]
    deal_value = node_data.get("deal_value")
    support_cost = node_data.get("support_cost", 0)

    if deal_value is None:
        return None

    # Calculate years active: from close_date to churn_date (or today if still active)
    from datetime import datetime
    close_date_str = node_data.get("close_date")
    churn_date_str = node_data.get("churn_date")

    years_active = 1.0  # default: assume 1 year if no dates
    if close_date_str and churn_date_str:
        try:
            # Try parsing ISO format dates
            close = datetime.fromisoformat(close_date_str.replace("Z", "+00:00"))
            churn = datetime.fromisoformat(churn_date_str.replace("Z", "+00:00"))
            years_active = (churn - close).days / 365.0
        except (ValueError, AttributeError, TypeError):
            pass  # Use default 1.0

    ltv = (float(deal_value) * years_active) - float(support_cost)
    return max(0.0, ltv)  # LTV cannot be negative


def quality_score(G: nx.Graph, company_id: str, all_companies: list[str] | None = None) -> float:
    """
    Calculate quality score based on LTV and NPS.

    Quality = (ltv_score × 0.4) + (nps_score × 0.6)

    Returns a score between 0.0 and 1.0.
    """
    node_data = G.nodes[company_id]
    nps_score_raw = node_data.get("nps_score")
    ltv = calculate_ltv(G, company_id)

    # NPS score: typically 0-10 scale, normalize to 0-1
    nps_contribution = 0.0
    if nps_score_raw is not None:
        try:
            nps_value = float(nps_score_raw)
            nps_contribution = _clamp(nps_value / 10.0)
        except (ValueError, TypeError):
            pass

    # LTV score: based on median LTV of all companies
    ltv_contribution = 0.0
    if ltv is not None and ltv > 0:
        if all_companies is None:
            # Single-company scoring: assume LTV is good if positive
            ltv_contribution = min(ltv / 100_000, 1.0)  # normalized against $100K baseline
        else:
            # Multi-company scoring: normalize against median
            ltv_values = []
            for cid in all_companies:
                company_ltv = calculate_ltv(G, cid)
                if company_ltv is not None and company_ltv > 0:
                    ltv_values.append(company_ltv)
            if ltv_values:
                median_ltv = sorted(ltv_values)[len(ltv_values) // 2]
                if median_ltv > 0:
                    ltv_contribution = min(ltv / median_ltv, 1.0)

    score = (ltv_contribution * 0.4) + (nps_contribution * 0.6)
    return round(_clamp(score), 4)
