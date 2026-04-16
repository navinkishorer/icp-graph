# generate report markdown for both legacy graph and ICP workflows
from __future__ import annotations

import re
from datetime import date

import networkx as nx

from .score import ICPScore


def _safe_community_name(label: str) -> str:
    cleaned = re.sub(r'[\\/*?:"<>|#^[\]]', "", label.replace("\r\n", " ").replace("\r", " ").replace("\n", " ")).strip()
    cleaned = re.sub(r"\.(md|mdx|markdown)$", "", cleaned, flags=re.IGNORECASE)
    return cleaned or "unnamed"


def _as_score_dict(score: ICPScore | dict) -> dict:
    if isinstance(score, dict):
        return score
    return score.__dict__


def _ascii_histogram(scores: list[float]) -> list[str]:
    if not scores:
        return ["- 0.0-0.2: (0)", "- 0.2-0.4: (0)", "- 0.4-0.6: (0)", "- 0.6-0.8: (0)", "- 0.8-1.0: (0)"]
    buckets = [0, 0, 0, 0, 0]
    for score in scores:
        index = min(int(score * 5), 4)
        buckets[index] += 1
    labels = ["0.0-0.2", "0.2-0.4", "0.4-0.6", "0.6-0.8", "0.8-1.0"]
    return [f"- {label}: {'#' * count} ({count})" for label, count in zip(labels, buckets)]


def _render_legacy_report(
    G: nx.Graph,
    communities: dict[int, list[str]],
    cohesion_scores: dict[int, float],
    community_labels: dict[int, str],
    god_node_list: list[dict],
    surprise_list: list[dict],
    detection_result: dict,
    token_cost: dict,
    root: str,
    suggested_questions: list[dict] | None = None,
) -> str:
    today = date.today().isoformat()

    confidences = [d.get("confidence", "EXTRACTED") for _, _, d in G.edges(data=True)]
    total = len(confidences) or 1
    ext_pct = round(confidences.count("EXTRACTED") / total * 100)
    inf_pct = round(confidences.count("INFERRED") / total * 100)
    amb_pct = round(confidences.count("AMBIGUOUS") / total * 100)

    inf_edges = [(u, v, d) for u, v, d in G.edges(data=True) if d.get("confidence") == "INFERRED"]
    inf_scores = [d.get("confidence_score", 0.5) for _, _, d in inf_edges]
    inf_avg = round(sum(inf_scores) / len(inf_scores), 2) if inf_scores else None

    lines = [
        f"# Graph Report - {root}  ({today})",
        "",
        "## Corpus Check",
    ]
    if detection_result.get("warning"):
        lines.append(f"- {detection_result['warning']}")
    else:
        lines += [
            f"- {detection_result['total_files']} files · ~{detection_result['total_words']:,} words",
            "- Verdict: corpus is large enough that graph structure adds value.",
        ]

    lines += [
        "",
        "## Summary",
        f"- {G.number_of_nodes()} nodes · {G.number_of_edges()} edges · {len(communities)} communities detected",
        f"- Extraction: {ext_pct}% EXTRACTED · {inf_pct}% INFERRED · {amb_pct}% AMBIGUOUS"
        + (f" · INFERRED: {len(inf_edges)} edges (avg confidence: {inf_avg})" if inf_avg is not None else ""),
        f"- Token cost: {token_cost.get('input', 0):,} input · {token_cost.get('output', 0):,} output",
    ]

    if communities:
        lines += ["", "## Community Hubs (Navigation)"]
        for cid in communities:
            label = community_labels.get(cid, f"Community {cid}")
            safe = _safe_community_name(label)
            lines.append(f"- [[_COMMUNITY_{safe}|{label}]]")

    lines += ["", "## God Nodes (most connected - your core abstractions)"]
    for index, node in enumerate(god_node_list, 1):
        lines.append(f"{index}. `{node['label']}` - {node['edges']} edges")

    lines += ["", "## Surprising Connections (you probably didn't know these)"]
    if surprise_list:
        for surprise in surprise_list:
            relation = surprise.get("relation", "related_to")
            note = surprise.get("note", "")
            files = surprise.get("source_files", ["", ""])
            conf = surprise.get("confidence", "EXTRACTED")
            cscore = surprise.get("confidence_score")
            conf_tag = f"INFERRED {cscore:.2f}" if conf == "INFERRED" and cscore is not None else conf
            sem_tag = " [semantically similar]" if relation == "semantically_similar_to" else ""
            lines += [
                f"- `{surprise['source']}` --{relation}--> `{surprise['target']}`  [{conf_tag}]{sem_tag}",
                f"  {files[0]} → {files[1]}" + (f"  _{note}_" if note else ""),
            ]
    else:
        lines.append("- None detected - all connections are within the same source files.")

    hyperedges = G.graph.get("hyperedges", [])
    if hyperedges:
        lines += ["", "## Hyperedges (group relationships)"]
        for hyperedge in hyperedges:
            node_labels = ", ".join(hyperedge.get("nodes", []))
            conf = hyperedge.get("confidence", "INFERRED")
            cscore = hyperedge.get("confidence_score")
            conf_tag = f"{conf} {cscore:.2f}" if cscore is not None else conf
            lines.append(f"- **{hyperedge.get('label', hyperedge.get('id', ''))}** — {node_labels} [{conf_tag}]")

    lines += ["", "## Communities"]
    from .analyze import _is_concept_node, _is_file_node
    for cid, nodes in communities.items():
        label = community_labels.get(cid, f"Community {cid}")
        score = cohesion_scores.get(cid, 0.0)
        real_nodes = [node for node in nodes if not _is_file_node(G, node)]
        display = [G.nodes[node].get("label", node) for node in real_nodes[:8]]
        suffix = f" (+{len(real_nodes)-8} more)" if len(real_nodes) > 8 else ""
        lines += [
            "",
            f"### Community {cid} - \"{label}\"",
            f"Cohesion: {score}",
            f"Nodes ({len(real_nodes)}): {', '.join(display)}{suffix}",
        ]

    ambiguous = [(u, v, d) for u, v, d in G.edges(data=True) if d.get("confidence") == "AMBIGUOUS"]
    if ambiguous:
        lines += ["", "## Ambiguous Edges - Review These"]
        for u, v, data in ambiguous:
            ul = G.nodes[u].get("label", u)
            vl = G.nodes[v].get("label", v)
            lines += [
                f"- `{ul}` → `{vl}`  [AMBIGUOUS]",
                f"  {data.get('source_file', '')} · relation: {data.get('relation', 'unknown')}",
            ]

    isolated = [
        node for node in G.nodes()
        if G.degree(node) <= 1 and not _is_file_node(G, node) and not _is_concept_node(G, node)
    ]
    thin_communities = {cid: nodes for cid, nodes in communities.items() if len(nodes) < 3}
    gap_count = len(isolated) + len(thin_communities)

    if gap_count > 0 or amb_pct > 20:
        lines += ["", "## Knowledge Gaps"]
        if isolated:
            isolated_labels = [G.nodes[node].get("label", node) for node in isolated[:5]]
            suffix = f" (+{len(isolated)-5} more)" if len(isolated) > 5 else ""
            lines.append(f"- **{len(isolated)} isolated node(s):** {', '.join(f'`{label}`' for label in isolated_labels)}{suffix}")
            lines.append("  These have ≤1 connection - possible missing edges or undocumented components.")
        if thin_communities:
            for cid, nodes in thin_communities.items():
                label = community_labels.get(cid, f"Community {cid}")
                node_labels = [G.nodes[node].get("label", node) for node in nodes]
                lines.append(f"- **Thin community `{label}`** ({len(nodes)} nodes): {', '.join(f'`{node_label}`' for node_label in node_labels)}")
                lines.append("  Too small to be a meaningful cluster - may be noise or needs more connections extracted.")
        if amb_pct > 20:
            lines.append(f"- **High ambiguity: {amb_pct}% of edges are AMBIGUOUS.** Review the Ambiguous Edges section above.")

    if suggested_questions:
        lines += ["", "## Suggested Questions"]
        no_signal = len(suggested_questions) == 1 and suggested_questions[0].get("type") == "no_signal"
        if no_signal:
            lines.append(f"_{suggested_questions[0]['why']}_")
        else:
            lines.append("_Questions this graph is uniquely positioned to answer:_")
            lines.append("")
            for question in suggested_questions:
                if question.get("question"):
                    lines.append(f"- **{question['question']}**")
                    lines.append(f"  _{question['why']}_")

    return "\n".join(lines)


def _render_icp_report(
    G: nx.Graph,
    communities: dict[int, list[str]],
    cohesion_scores: dict[int, float],
    community_labels: dict[int, str],
    company_scores: list[ICPScore | dict],
    segment_scores: dict[int, dict],
    feature_matrix: dict,
    hidden_correlation_list: list[dict],
    detection_result: dict,
    token_cost: dict,
    root: str,
    icp_questions: list[dict] | None = None,
) -> str:
    today = date.today().isoformat()
    score_dicts = [_as_score_dict(score) for score in company_scores]
    values = [float(score["icp_score"]) for score in score_dicts]
    median_score = sorted(values)[len(values) // 2] if values else 0.0
    file_counts = detection_result.get("files", {})

    lines = [
        f"# ICP Report - {root}  ({today})",
        "",
        "## Corpus Check",
        f"- crm_export: {len(file_counts.get('crm_export', []))}",
        f"- transcript: {len(file_counts.get('transcript', []))}",
        f"- survey: {len(file_counts.get('survey', []))}",
        f"- document: {len(file_counts.get('document', []))}",
        "",
        "## ICP Score Summary",
        f"- {len(score_dicts)} companies scored",
        f"- Top score: {max(values):.2f}" if values else "- Top score: 0.00",
        f"- Median score: {median_score:.2f}",
    ]
    lines.extend(_ascii_histogram(values))

    lines += ["", "## Segment Heatmap", "| Segment | ICP Score | Companies | Won | Lost | Top Pain Points |", "| --- | --- | --- | --- | --- | --- |"]
    for community_id, segment_data in sorted(segment_scores.items()):
        label = community_labels.get(community_id, f"Segment {community_id}")
        top_pains = ", ".join(segment_data.get("top_pain_points", [])[:3]) or "-"
        lines.append(
            f"| {label} | {segment_data.get('score', 0):.2f} | {segment_data.get('companies', 0)} | "
            f"{segment_data.get('won', 0)} | {segment_data.get('lost', 0)} | {top_pains} |"
        )

    lines += ["", "## Top Companies By ICP Score", "| Rank | Company | Score | Pain | Feature | Context | Coverage | Deal |", "| --- | --- | --- | --- | --- | --- | --- | --- |"]
    for index, score in enumerate(sorted(score_dicts, key=lambda item: item["icp_score"], reverse=True), start=1):
        lines.append(
            f"| {index} | {score['label']} | {score['icp_score']:.2f} | {score['pain_score']:.2f} | "
            f"{score['feature_score']:.2f} | {score['context_score']:.2f} | {score['coverage_score']:.2f} | "
            f"{score.get('deal_outcome') or '-'} |"
        )

    # Phase 1: Quality Metrics
    from .score import calculate_ltv, quality_score
    company_ids_all = [score["company_id"] for score in score_dicts]
    ltv_scores = []
    quality_scores_by_id = {}
    for cid in company_ids_all:
        ltv = calculate_ltv(G, cid)
        if ltv is not None and ltv > 0:
            ltv_scores.append((cid, ltv))
        qscore = quality_score(G, cid, company_ids_all)
        quality_scores_by_id[cid] = qscore

    if ltv_scores:
        ltv_scores.sort(key=lambda x: x[1], reverse=True)
        lines += ["", "## Top Companies By Lifetime Value (Phase 1)", "| Rank | Company | LTV | NPS | Deal Outcome |", "| --- | --- | --- | --- | --- |"]
        for index, (cid, ltv) in enumerate(ltv_scores[:10], start=1):
            company_label = next((s["label"] for s in score_dicts if s["company_id"] == cid), cid)
            nps = G.nodes[cid].get("nps_score", "-")
            deal = G.nodes[cid].get("deal_outcome", "-")
            lines.append(f"| {index} | {company_label} | ${ltv:,.0f} | {nps} | {deal} |")

    # Phase 2: Decision-Maker Buying Committees
    from .analyze import analyze_buying_committee, analyze_compliance_fit, analyze_geographic_segments
    has_buying_committees = False
    committee_summary = []
    for score in score_dicts:
        cid = score["company_id"]
        committee = analyze_buying_committee(G, cid)
        if committee["committee_size"] > 0:
            has_buying_committees = True
            committee_summary.append({
                "company": score["label"],
                "size": committee["committee_size"],
                "complexity": committee["complexity"],
                "has_blocker": committee["has_blocker"],
                "roles": committee["roles"],
            })

    if has_buying_committees:
        lines += ["", "## Buying Committees (Phase 2)", "| Company | Size | Complexity | Has Blocker | Roles |", "| --- | --- | --- | --- | --- |"]
        for committee in committee_summary:
            roles_str = ", ".join(f"{role} ({count})" for role, count in committee["roles"].items())
            blocker_icon = "⚠️" if committee["has_blocker"] else "✓"
            lines.append(f"| {committee['company']} | {committee['size']} | {committee['complexity']} | {blocker_icon} | {roles_str} |")

    # Phase 3: Geographic & Regulatory Requirements
    geo_segments = analyze_geographic_segments(G, communities, score_dicts)

    if geo_segments["by_region"] and any(len(v.get("companies", [])) > 0 for v in geo_segments["by_region"].values()):
        lines += ["", "## Geographic Segments (Phase 3)", "| Region | Companies | Avg ICP | Compliance Requirements |", "| --- | --- | --- | --- |"]
        for region, data in sorted(geo_segments["by_region"].items()):
            if data["companies"]:
                reqs = ", ".join(data["requirements"]) if data["requirements"] else "None"
                lines.append(f"| {region} | {data['count']} | {data['avg_score']:.2f} | {reqs} |")

    # Phase 3: Compliance Requirements Summary
    has_compliance = False
    compliance_by_company = []
    for score in score_dicts:
        cid = score["company_id"]
        compliance = analyze_compliance_fit(G, cid)
        if compliance["requirements"]:
            has_compliance = True
            compliance_by_company.append({
                "company": score["label"],
                "requirements": compliance["requirements"],
                "coverage": compliance["coverage"],
                "is_compliant": compliance["is_compliant"],
                "gaps": compliance["gaps"],
            })

    if has_compliance:
        lines += ["", "## Compliance Requirements (Phase 3)", "| Company | Requirements | Coverage | Compliant | Gaps |", "| --- | --- | --- | --- | --- |"]
        for comp in compliance_by_company:
            reqs_str = ", ".join(comp["requirements"])
            gaps_str = ", ".join(comp["gaps"]) if comp["gaps"] else "-"
            compliant_icon = "✅" if comp["is_compliant"] else "❌"
            lines.append(f"| {comp['company']} | {reqs_str} | {comp['coverage']:.0%} | {compliant_icon} | {gaps_str} |")

    from .analyze import anchor_nodes

    lines += ["", "## Core ICP Signals / Anchor Nodes"]
    for anchor in anchor_nodes(G, top_n=10, node_types={"PainPoint", "UseCase", "Feature"}):
        lines.append(f"- `{anchor['label']}` ({anchor.get('node_type', 'unknown')}) - {anchor['edges']} edges")

    lines += ["", "## Feature-Segment Fit Matrix", "| Feature | Segment Counts |", "| --- | --- |"]
    for feature, segments in sorted(feature_matrix.get("matrix", {}).items()):
        segment_counts = ", ".join(f"{segment}: {count}" for segment, count in sorted(segments.items()))
        lines.append(f"| {feature} | {segment_counts or '-'} |")

    lines += ["", "## Hidden Correlations"]
    if hidden_correlation_list:
        for item in hidden_correlation_list:
            lines.append(f"- **{item.get('title', 'Correlation')}**: {item.get('note', '')}")
    else:
        lines.append("- None detected.")

    lines += ["", "## Segment Details"]
    company_by_id = {score["company_id"]: score for score in score_dicts}
    for community_id, node_ids in communities.items():
        label = community_labels.get(community_id, f"Segment {community_id}")
        company_ids = [node_id for node_id in node_ids if node_id in company_by_id]
        pain_points = sorted({pain for node_id in company_ids for pain in company_by_id[node_id]["pain_points"]})
        features = sorted({feature for node_id in company_ids for feature in company_by_id[node_id]["features"]})
        objections = sorted({objection for node_id in company_ids for objection in company_by_id[node_id]["objections"]})
        lines.append(f"- **{label}**")
        lines.append(f"  cohesion={cohesion_scores.get(community_id, 0):.2f}; icp={segment_scores.get(community_id, {}).get('score', 0):.2f}")
        lines.append(f"  pain_points={', '.join(pain_points[:5]) or '-'}")
        lines.append(f"  features={', '.join(features[:5]) or '-'}")
        lines.append(f"  objections={', '.join(objections[:5]) or '-'}")

    lines += ["", "## Knowledge Gaps"]
    no_pain = [score["label"] for score in score_dicts if not score["pain_points"]]
    pain_without_feature = [score["label"] for score in score_dicts if score["pain_points"] and not score["features"]]
    ambiguous = [score["label"] for score in score_dicts if score["confidence_breakdown"].get("AMBIGUOUS", 0) > 0]
    lines.append(f"- Companies with no pain points: {', '.join(no_pain) or 'None'}")
    lines.append(f"- Pain points with no mapped features: {', '.join(pain_without_feature) or 'None'}")
    lines.append(f"- High-score companies with ambiguous evidence: {', '.join(ambiguous) or 'None'}")

    lines += ["", "## ICP Questions"]
    for question in icp_questions or []:
        if question.get("question"):
            lines.append(f"- **{question['question']}**")
            lines.append(f"  _{question['why']}_")
        else:
            lines.append(f"- {question.get('why', 'No questions generated.')}")

    lines += ["", "## Token Cost", f"- Token cost: {token_cost.get('input', 0):,} input · {token_cost.get('output', 0):,} output"]
    return "\n".join(lines)


def generate(
    G: nx.Graph,
    communities: dict[int, list[str]],
    cohesion_scores: dict[int, float],
    community_labels: dict[int, str],
    god_node_list: list[dict] | None,
    surprise_list: list[dict] | None,
    detection_result: dict,
    token_cost: dict,
    root: str,
    suggested_questions: list[dict] | None = None,
    *,
    company_scores: list[ICPScore | dict] | None = None,
    segment_scores: dict[int, dict] | None = None,
    feature_matrix: dict | None = None,
    hidden_correlation_list: list[dict] | None = None,
    icp_questions: list[dict] | None = None,
) -> str:
    if company_scores is not None:
        return _render_icp_report(
            G,
            communities,
            cohesion_scores,
            community_labels,
            company_scores,
            segment_scores or {},
            feature_matrix or {},
            hidden_correlation_list or [],
            detection_result,
            token_cost,
            root,
            icp_questions=icp_questions,
        )
    return _render_legacy_report(
        G,
        communities,
        cohesion_scores,
        community_labels,
        god_node_list or [],
        surprise_list or [],
        detection_result,
        token_cost,
        root,
        suggested_questions=suggested_questions,
    )
