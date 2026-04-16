"""Graph analysis: god nodes (most connected), surprising connections (cross-community), suggested questions."""
from __future__ import annotations
import networkx as nx
from .score import ICPScore


def _node_community_map(communities: dict[int, list[str]]) -> dict[str, int]:
    """Invert communities dict: node_id -> community_id."""
    return {n: cid for cid, nodes in communities.items() for n in nodes}


def _is_file_node(G: nx.Graph, node_id: str) -> bool:
    """
    Return True if this node is a file-level hub node (e.g. 'client', 'models')
    or an AST method stub (e.g. '.auth_flow()', '.__init__()').

    These are synthetic nodes created by the AST extractor and should be excluded
    from god nodes, surprising connections, and knowledge gap reporting.
    """
    attrs = G.nodes[node_id]
    label = attrs.get("label", "")
    if not label:
        return False
    # File-level hub: label matches the actual source filename (not just any label ending in .py)
    source_file = attrs.get("source_file", "")
    if source_file:
        from pathlib import Path as _Path
        if label == _Path(source_file).name:
            return True
    # Method stub: AST extractor labels methods as '.method_name()'
    if label.startswith(".") and label.endswith("()"):
        return True
    # Module-level function stub: labeled 'function_name()' - only has a contains edge
    # These are real functions but structurally isolated by definition; not a gap worth flagging
    if label.endswith("()") and G.degree(node_id) <= 1:
        return True
    return False


def god_nodes(G: nx.Graph, top_n: int = 10) -> list[dict]:
    """Return the top_n most-connected real entities - the core abstractions.

    File-level hub nodes are excluded: they accumulate import/contains edges
    mechanically and don't represent meaningful architectural abstractions.
    """
    degree = dict(G.degree())
    sorted_nodes = sorted(degree.items(), key=lambda x: x[1], reverse=True)
    result = []
    for node_id, deg in sorted_nodes:
        if _is_file_node(G, node_id) or _is_concept_node(G, node_id):
            continue
        result.append({
            "id": node_id,
            "label": G.nodes[node_id].get("label", node_id),
            "edges": deg,
        })
        if len(result) >= top_n:
            break
    return result


def surprising_connections(
    G: nx.Graph,
    communities: dict[int, list[str]] | None = None,
    top_n: int = 5,
) -> list[dict]:
    """
    Find connections that are genuinely surprising - not obvious from file structure.

    Strategy:
    - Multi-file corpora: cross-file edges between real entities (not concept nodes).
      Sorted AMBIGUOUS → INFERRED → EXTRACTED.
    - Single-file / single-source corpora: cross-community edges that bridge
      distant parts of the graph (betweenness centrality on edges).
      These reveal non-obvious structural couplings.

    Concept nodes (empty source_file, or injected semantic annotations) are excluded
    from surprising connections because they are intentional, not discovered.
    """
    # Identify unique source files (ignore empty/null source_file)
    source_files = {
        data.get("source_file", "")
        for _, data in G.nodes(data=True)
        if data.get("source_file", "")
    }
    is_multi_source = len(source_files) > 1

    if is_multi_source:
        return _cross_file_surprises(G, communities or {}, top_n)
    else:
        return _cross_community_surprises(G, communities or {}, top_n)


def _is_concept_node(G: nx.Graph, node_id: str) -> bool:
    """
    Return True if this node is a manually-injected semantic concept node
    rather than a real entity found in source code.

    Signals:
    - Empty source_file
    - source_file doesn't look like a real file path (no extension)
    """
    data = G.nodes[node_id]
    source = data.get("source_file", "")
    if not source:
        return True
    # Has no file extension → probably a concept label, not a real file
    if "." not in source.split("/")[-1]:
        return True
    return False


from icpgraph.detect import CODE_EXTENSIONS, DOC_EXTENSIONS, PAPER_EXTENSIONS, IMAGE_EXTENSIONS


def _file_category(path: str) -> str:
    ext = ("." + path.rsplit(".", 1)[-1].lower()) if "." in path else ""
    if ext in CODE_EXTENSIONS:
        return "code"
    if ext in PAPER_EXTENSIONS:
        return "paper"
    if ext in IMAGE_EXTENSIONS:
        return "image"
    return "doc"


def anchor_nodes(
    G: nx.Graph,
    top_n: int = 10,
    node_types: set[str] | None = None,
) -> list[dict]:
    """Return ICP-centric anchor nodes, defaulting to pains and use cases."""
    preferred = node_types or {"PainPoint", "UseCase"}
    degree = dict(G.degree())
    anchors = []
    for node_id, deg in sorted(degree.items(), key=lambda item: item[1], reverse=True):
        current_type = G.nodes[node_id].get("node_type")
        if _is_file_node(G, node_id):
            continue
        if current_type is None and _is_concept_node(G, node_id):
            continue
        if current_type not in preferred:
            continue
        anchors.append(
            {
                "id": node_id,
                "label": G.nodes[node_id].get("label", node_id),
                "node_type": current_type,
                "edges": deg,
            }
        )
        if len(anchors) >= top_n:
            return anchors
    if anchors:
        return anchors
    return god_nodes(G, top_n=top_n)


def hidden_correlations(
    G: nx.Graph,
    communities: dict[int, list[str]],
    company_scores: list[ICPScore],
    top_n: int = 7,
) -> list[dict]:
    """Surface ICP-specific cross-segment and deal-pattern correlations."""
    correlations: list[dict] = []
    segment_by_company = {score.company_id: score.segment or "Unsegmented" for score in company_scores}

    pain_to_segments: dict[str, set[str]] = {}
    for score in company_scores:
        for pain_point in score.pain_points:
            pain_to_segments.setdefault(pain_point, set()).add(score.segment or "Unsegmented")
    for pain_point, segments in pain_to_segments.items():
        if len(segments) >= 2:
            correlations.append(
                {
                    "type": "cross_segment_pain",
                    "title": pain_point,
                    "segments": sorted(segments),
                    "note": f"`{pain_point}` appears across {len(segments)} segments.",
                }
            )

    feature_outcomes: dict[str, set[str]] = {}
    for score in company_scores:
        outcome = score.deal_outcome or "open"
        for feature in score.features:
            feature_outcomes.setdefault(feature, set()).add(outcome)
    for feature, outcomes in feature_outcomes.items():
        if "won" in outcomes and "lost" in outcomes:
            correlations.append(
                {
                    "type": "feature_ambiguity",
                    "title": feature,
                    "segments": sorted(
                        {
                            segment_by_company.get(score.company_id, "Unsegmented")
                            for score in company_scores
                            if feature in score.features
                        }
                    ),
                    "note": f"`{feature}` appears in both won and lost deals.",
                }
            )

    for score in company_scores:
        if score.objections and score.triggers:
            correlations.append(
                {
                    "type": "objection_trigger_pair",
                    "title": score.label,
                    "segments": [score.segment or "Unsegmented"],
                    "note": f"Triggers {score.triggers} co-occur with objections {score.objections}.",
                }
            )

    correlations.sort(key=lambda item: (item["type"], item["title"]))
    return correlations[:top_n]


def _top_level_dir(path: str) -> str:
    """Return the first path component - used to detect cross-repo edges."""
    return path.split("/")[0] if "/" in path else path


def _surprise_score(
    G: nx.Graph,
    u: str,
    v: str,
    data: dict,
    node_community: dict[str, int],
    u_source: str,
    v_source: str,
) -> tuple[int, list[str]]:
    """Score how surprising a cross-file edge is. Returns (score, reasons)."""
    score = 0
    reasons: list[str] = []

    # 1. Confidence weight - uncertain connections are more noteworthy
    conf = data.get("confidence", "EXTRACTED")
    conf_bonus = {"AMBIGUOUS": 3, "INFERRED": 2, "EXTRACTED": 1}.get(conf, 1)
    score += conf_bonus
    if conf in ("AMBIGUOUS", "INFERRED"):
        reasons.append(f"{conf.lower()} connection - not explicitly stated in source")

    # 2. Cross file-type bonus - code↔paper or code↔image is non-obvious
    cat_u = _file_category(u_source)
    cat_v = _file_category(v_source)
    if cat_u != cat_v:
        score += 2
        reasons.append(f"crosses file types ({cat_u} ↔ {cat_v})")

    # 3. Cross-repo bonus - different top-level directory
    if _top_level_dir(u_source) != _top_level_dir(v_source):
        score += 2
        reasons.append("connects across different repos/directories")

    # 4. Cross-community bonus - Leiden says these are structurally distant
    cid_u = node_community.get(u)
    cid_v = node_community.get(v)
    if cid_u is not None and cid_v is not None and cid_u != cid_v:
        score += 1
        reasons.append("bridges separate communities")

    # 4b. Semantic similarity bonus - non-obvious conceptual links score higher
    if data.get("relation") == "semantically_similar_to":
        score = int(score * 1.5)
        reasons.append("semantically similar concepts with no structural link")

    # 5. Peripheral→hub: a low-degree node connecting to a high-degree one
    deg_u = G.degree(u)
    deg_v = G.degree(v)
    if min(deg_u, deg_v) <= 2 and max(deg_u, deg_v) >= 5:
        score += 1
        peripheral = G.nodes[u].get("label", u) if deg_u <= 2 else G.nodes[v].get("label", v)
        hub = G.nodes[v].get("label", v) if deg_u <= 2 else G.nodes[u].get("label", u)
        reasons.append(f"peripheral node `{peripheral}` unexpectedly reaches hub `{hub}`")

    return score, reasons


def _cross_file_surprises(G: nx.Graph, communities: dict[int, list[str]], top_n: int) -> list[dict]:
    """
    Cross-file edges between real code/doc entities, ranked by a composite
    surprise score rather than confidence alone.

    Surprise score accounts for:
    - Confidence (AMBIGUOUS > INFERRED > EXTRACTED)
    - Cross file-type (code↔paper is more surprising than code↔code)
    - Cross-repo (different top-level directory)
    - Cross-community (Leiden says structurally distant)
    - Peripheral→hub (low-degree node reaching a god node)

    Each result includes a 'why' field explaining what makes it non-obvious.
    """
    node_community = _node_community_map(communities)
    candidates = []

    for u, v, data in G.edges(data=True):
        relation = data.get("relation", "")
        if relation in ("imports", "imports_from", "contains", "method"):
            continue
        if _is_concept_node(G, u) or _is_concept_node(G, v):
            continue
        if _is_file_node(G, u) or _is_file_node(G, v):
            continue

        u_source = G.nodes[u].get("source_file", "")
        v_source = G.nodes[v].get("source_file", "")

        if not u_source or not v_source or u_source == v_source:
            continue

        score, reasons = _surprise_score(G, u, v, data, node_community, u_source, v_source)
        src_id = data.get("_src", u)
        if src_id not in G.nodes:
            src_id = u
        tgt_id = data.get("_tgt", v)
        if tgt_id not in G.nodes:
            tgt_id = v
        candidates.append({
            "_score": score,
            "source": G.nodes[src_id].get("label", src_id),
            "target": G.nodes[tgt_id].get("label", tgt_id),
            "source_files": [
                G.nodes[src_id].get("source_file", ""),
                G.nodes[tgt_id].get("source_file", ""),
            ],
            "confidence": data.get("confidence", "EXTRACTED"),
            "relation": relation,
            "why": "; ".join(reasons) if reasons else "cross-file semantic connection",
        })

    candidates.sort(key=lambda x: x["_score"], reverse=True)
    for c in candidates:
        c.pop("_score")

    if candidates:
        return candidates[:top_n]

    return _cross_community_surprises(G, communities, top_n)


def _cross_community_surprises(
    G: nx.Graph,
    communities: dict[int, list[str]],
    top_n: int,
) -> list[dict]:
    """
    For single-source corpora: find edges that bridge different communities.
    These are surprising because Leiden grouped everything else tightly -
    these edges cut across the natural structure.

    Falls back to high-betweenness edges if no community info is provided.
    """
    if not communities:
        # No community info - use edge betweenness centrality
        if G.number_of_edges() == 0:
            return []
        if G.number_of_nodes() > 5000:
            return []
        betweenness = nx.edge_betweenness_centrality(G)
        top_edges = sorted(betweenness.items(), key=lambda x: x[1], reverse=True)[:top_n]
        result = []
        for edge_key, score in top_edges:
            if len(edge_key) == 3:
                u, v, _ = edge_key
            else:
                u, v = edge_key
            if isinstance(G, (nx.MultiGraph, nx.MultiDiGraph)):
                raw = G.get_edge_data(u, v, default={})
                data = next(iter(raw.values()), {})
            else:
                data = G.get_edge_data(u, v, default={})
            result.append({
                "source": G.nodes[u].get("label", u),
                "target": G.nodes[v].get("label", v),
                "source_files": [
                    G.nodes[u].get("source_file", ""),
                    G.nodes[v].get("source_file", ""),
                ],
                "confidence": data.get("confidence", "EXTRACTED"),
                "relation": data.get("relation", ""),
                "note": f"Bridges graph structure (betweenness={score:.3f})",
            })
        return result

    # Build node → community map
    node_community = _node_community_map(communities)

    surprises = []
    for u, v, data in G.edges(data=True):
        cid_u = node_community.get(u)
        cid_v = node_community.get(v)
        if cid_u is None or cid_v is None or cid_u == cid_v:
            continue
        # Skip file hub nodes and plain structural edges
        if _is_file_node(G, u) or _is_file_node(G, v):
            continue
        relation = data.get("relation", "")
        if relation in ("imports", "imports_from", "contains", "method"):
            continue
        # This edge crosses community boundaries - interesting
        confidence = data.get("confidence", "EXTRACTED")
        src_id = data.get("_src", u)
        if src_id not in G.nodes:
            src_id = u
        tgt_id = data.get("_tgt", v)
        if tgt_id not in G.nodes:
            tgt_id = v
        surprises.append({
            "source": G.nodes[src_id].get("label", src_id),
            "target": G.nodes[tgt_id].get("label", tgt_id),
            "source_files": [
                G.nodes[src_id].get("source_file", ""),
                G.nodes[tgt_id].get("source_file", ""),
            ],
            "confidence": confidence,
            "relation": relation,
            "note": f"Bridges community {cid_u} → community {cid_v}",
            "_pair": tuple(sorted([cid_u, cid_v])),
        })

    # Sort: AMBIGUOUS first, then INFERRED, then EXTRACTED
    order = {"AMBIGUOUS": 0, "INFERRED": 1, "EXTRACTED": 2}
    surprises.sort(key=lambda x: order.get(x["confidence"], 3))

    # Deduplicate by community pair - one representative edge per (A→B) boundary.
    # Without this, a single high-betweenness god node dominates all results.
    seen_pairs: set[tuple] = set()
    deduped = []
    for s in surprises:
        pair = s.pop("_pair")
        if pair not in seen_pairs:
            seen_pairs.add(pair)
            deduped.append(s)
    return deduped[:top_n]


def suggest_icp_questions(
    G: nx.Graph,
    communities: dict[int, list[str]],
    community_labels: dict[int, str],
    company_scores: list[ICPScore],
    top_n: int = 7,
) -> list[dict]:
    """Generate ICP questions from scoring gaps and ambiguous evidence."""
    questions: list[dict] = []

    for score in company_scores:
        if not score.pain_points:
            questions.append(
                {
                    "type": "missing_pain_points",
                    "question": f"How do we validate pain for `{score.label}` in `{score.segment or 'Unsegmented'}`?",
                    "why": "Company has no extracted pain points, so the fit score lacks direct evidence.",
                }
            )
        if score.pain_points and not score.features:
            questions.append(
                {
                    "type": "pain_without_feature",
                    "question": f"Why are we not clearly addressing `{score.pain_points[0]}` for `{score.label}`?",
                    "why": "Pain exists without a matching feature signal.",
                }
            )
        if score.icp_score >= 0.6 and score.confidence_breakdown.get("AMBIGUOUS", 0) > 0:
            questions.append(
                {
                    "type": "high_score_ambiguity",
                    "question": f"Which offering tier or workflow resolves the ambiguity for `{score.label}`?",
                    "why": "High ICP score is still supported by at least one AMBIGUOUS edge.",
                }
            )

    company_nodes = {
        node_id for node_id, data in G.nodes(data=True)
        if data.get("node_type") == "Company"
    }
    for community_id, nodes in communities.items():
        if any(node_id in company_nodes for node_id in nodes):
            continue
        label = community_labels.get(community_id, f"Segment {community_id}")
        questions.append(
            {
                "type": "isolated_segment",
                "question": f"How do we engage the isolated segment `{label}`?",
                "why": "This community has no company nodes tied into the current ICP scoring surface.",
            }
        )

    if not questions:
        return [
            {
                "type": "no_signal",
                "question": None,
                "why": "No obvious ICP gaps found from the current score set.",
            }
        ]
    return questions[:top_n]


def suggest_questions(
    G: nx.Graph,
    communities: dict[int, list[str]],
    community_labels: dict[int, str],
    top_n: int = 7,
) -> list[dict]:
    """
    Generate questions the graph is uniquely positioned to answer.
    Based on: AMBIGUOUS edges, bridge nodes, underexplored god nodes, isolated nodes.
    Each question has a 'type', 'question', and 'why' field.
    """
    questions = []
    node_community = _node_community_map(communities)

    # 1. AMBIGUOUS edges → unresolved relationship questions
    for u, v, data in G.edges(data=True):
        if data.get("confidence") == "AMBIGUOUS":
            ul = G.nodes[u].get("label", u)
            vl = G.nodes[v].get("label", v)
            relation = data.get("relation", "related to")
            questions.append({
                "type": "ambiguous_edge",
                "question": f"What is the exact relationship between `{ul}` and `{vl}`?",
                "why": f"Edge tagged AMBIGUOUS (relation: {relation}) - confidence is low.",
            })

    # 2. Bridge nodes (high betweenness) → cross-cutting concern questions
    if G.number_of_edges() > 0:
        k = min(100, G.number_of_nodes()) if G.number_of_nodes() > 1000 else None
        betweenness = nx.betweenness_centrality(G, k=k)
        # Top bridge nodes that are NOT file-level hubs
        bridges = sorted(
            [(n, s) for n, s in betweenness.items()
             if not _is_file_node(G, n) and not _is_concept_node(G, n) and s > 0],
            key=lambda x: x[1],
            reverse=True,
        )[:3]
        for node_id, score in bridges:
            label = G.nodes[node_id].get("label", node_id)
            cid = node_community.get(node_id)
            comm_label = community_labels.get(cid, f"Community {cid}") if cid is not None else "unknown"
            neighbors = list(G.neighbors(node_id))
            neighbor_comms = {node_community.get(n) for n in neighbors if node_community.get(n) != cid}
            if neighbor_comms:
                other_labels = [community_labels.get(c, f"Community {c}") for c in neighbor_comms]
                questions.append({
                    "type": "bridge_node",
                    "question": f"Why does `{label}` connect `{comm_label}` to {', '.join(f'`{l}`' for l in other_labels)}?",
                    "why": f"High betweenness centrality ({score:.3f}) - this node is a cross-community bridge.",
                })

    # 3. God nodes with many INFERRED edges → verification questions
    degree = dict(G.degree())
    top_nodes = sorted(
        [(n, d) for n, d in degree.items() if not _is_file_node(G, n)],
        key=lambda x: x[1],
        reverse=True,
    )[:5]
    for node_id, _ in top_nodes:
        inferred = [
            (u, v, d) for u, v, d in G.edges(node_id, data=True)
            if d.get("confidence") == "INFERRED"
        ]
        if len(inferred) >= 2:
            label = G.nodes[node_id].get("label", node_id)
            # Use _src/_tgt to get the correct direction; fall back to v (the other node)
            others = []
            for u, v, d in inferred[:2]:
                src_id = d.get("_src", u)
                if src_id not in G.nodes:
                    src_id = u
                tgt_id = d.get("_tgt", v)
                if tgt_id not in G.nodes:
                    tgt_id = v
                other_id = tgt_id if src_id == node_id else src_id
                others.append(G.nodes[other_id].get("label", other_id))
            questions.append({
                "type": "verify_inferred",
                "question": f"Are the {len(inferred)} inferred relationships involving `{label}` (e.g. with `{others[0]}` and `{others[1]}`) actually correct?",
                "why": f"`{label}` has {len(inferred)} INFERRED edges - model-reasoned connections that need verification.",
            })

    # 4. Isolated or weakly-connected nodes → exploration questions
    isolated = [
        n for n in G.nodes()
        if G.degree(n) <= 1 and not _is_file_node(G, n) and not _is_concept_node(G, n)
    ]
    if isolated:
        labels = [G.nodes[n].get("label", n) for n in isolated[:3]]
        questions.append({
            "type": "isolated_nodes",
            "question": f"What connects {', '.join(f'`{l}`' for l in labels)} to the rest of the system?",
            "why": f"{len(isolated)} weakly-connected nodes found - possible documentation gaps or missing edges.",
        })

    # 5. Low-cohesion communities → structural questions
    from .cluster import cohesion_score
    for cid, nodes in communities.items():
        score = cohesion_score(G, nodes)
        if score < 0.15 and len(nodes) >= 5:
            label = community_labels.get(cid, f"Community {cid}")
            questions.append({
                "type": "low_cohesion",
                "question": f"Should `{label}` be split into smaller, more focused modules?",
                "why": f"Cohesion score {score} - nodes in this community are weakly interconnected.",
            })

    if not questions:
        return [{
            "type": "no_signal",
            "question": None,
            "why": (
                "Not enough signal to generate questions. "
                "This usually means the corpus has no AMBIGUOUS edges, no bridge nodes, "
                "no INFERRED relationships, and all communities are tightly cohesive. "
                "Add more files or run with --mode deep to extract richer edges."
            ),
        }]

    return questions[:top_n]


def graph_diff(G_old: nx.Graph, G_new: nx.Graph) -> dict:
    """Compare two graph snapshots and return what changed.

    Returns:
        {
          "new_nodes": [{"id": ..., "label": ...}],
          "removed_nodes": [{"id": ..., "label": ...}],
          "new_edges": [{"source": ..., "target": ..., "relation": ..., "confidence": ...}],
          "removed_edges": [...],
          "summary": "3 new nodes, 5 new edges, 1 node removed"
        }
    """
    old_nodes = set(G_old.nodes())
    new_nodes = set(G_new.nodes())

    added_node_ids = new_nodes - old_nodes
    removed_node_ids = old_nodes - new_nodes

    new_nodes_list = [
        {"id": n, "label": G_new.nodes[n].get("label", n)}
        for n in added_node_ids
    ]
    removed_nodes_list = [
        {"id": n, "label": G_old.nodes[n].get("label", n)}
        for n in removed_node_ids
    ]

    def edge_key(G: nx.Graph, u: str, v: str, data: dict) -> tuple:
        if G.is_directed():
            return (u, v, data.get("relation", ""))
        return (min(u, v), max(u, v), data.get("relation", ""))

    old_edge_keys = {
        edge_key(G_old, u, v, d)
        for u, v, d in G_old.edges(data=True)
    }
    new_edge_keys = {
        edge_key(G_new, u, v, d)
        for u, v, d in G_new.edges(data=True)
    }

    added_edge_keys = new_edge_keys - old_edge_keys
    removed_edge_keys = old_edge_keys - new_edge_keys

    new_edges_list = []
    for u, v, d in G_new.edges(data=True):
        if edge_key(G_new, u, v, d) in added_edge_keys:
            new_edges_list.append({
                "source": u,
                "target": v,
                "relation": d.get("relation", ""),
                "confidence": d.get("confidence", ""),
            })

    removed_edges_list = []
    for u, v, d in G_old.edges(data=True):
        if edge_key(G_old, u, v, d) in removed_edge_keys:
            removed_edges_list.append({
                "source": u,
                "target": v,
                "relation": d.get("relation", ""),
                "confidence": d.get("confidence", ""),
            })

    parts = []
    if new_nodes_list:
        parts.append(f"{len(new_nodes_list)} new node{'s' if len(new_nodes_list) != 1 else ''}")
    if new_edges_list:
        parts.append(f"{len(new_edges_list)} new edge{'s' if len(new_edges_list) != 1 else ''}")
    if removed_nodes_list:
        parts.append(f"{len(removed_nodes_list)} node{'s' if len(removed_nodes_list) != 1 else ''} removed")
    if removed_edges_list:
        parts.append(f"{len(removed_edges_list)} edge{'s' if len(removed_edges_list) != 1 else ''} removed")
    summary = ", ".join(parts) if parts else "no changes"

    return {
        "new_nodes": new_nodes_list,
        "removed_nodes": removed_nodes_list,
        "new_edges": new_edges_list,
        "removed_edges": removed_edges_list,
        "summary": summary,
    }


# Phase 2: Decision-Maker and Buying Committee Analysis

def analyze_buying_committee(G: nx.Graph, company_id: str) -> dict:
    """
    Analyze the buying committee structure for a company.

    Returns:
    {
        "committee_size": int,
        "roles": dict[str, int],  # {role: count}
        "has_blocker": bool,
        "requires_consensus": bool,
        "complexity": "Simple" | "Moderate" | "Complex",
        "decision_makers": [{"name": str, "role": str}]
    }
    """
    # Find DecisionMaker nodes connected to this company
    decision_makers = []
    roles_count = {}

    for neighbor in G.neighbors(company_id):
        if G.nodes[neighbor].get("node_type") == "DecisionMaker":
            dm_name = G.nodes[neighbor].get("label", neighbor)
            # Find the BuyingRole for this decision maker
            role_name = None
            for role_neighbor in G.neighbors(neighbor):
                if G.nodes[role_neighbor].get("node_type") == "BuyingRole":
                    role_name = G.nodes[role_neighbor].get("label", role_neighbor)
                    break

            if role_name:
                decision_makers.append({"name": dm_name, "role": role_name})
                roles_count[role_name] = roles_count.get(role_name, 0) + 1

    # Determine complexity
    committee_size = len(decision_makers)
    has_blocker = "Blocker" in roles_count
    has_multiple_roles = len(roles_count) > 1

    if committee_size <= 1:
        complexity = "Simple"
    elif committee_size <= 3 and not has_blocker:
        complexity = "Moderate"
    else:
        complexity = "Complex"

    requires_consensus = committee_size > 1 and has_multiple_roles

    return {
        "committee_size": committee_size,
        "roles": roles_count,
        "has_blocker": has_blocker,
        "requires_consensus": requires_consensus,
        "complexity": complexity,
        "decision_makers": decision_makers,
    }


def analyze_pain_by_role(G: nx.Graph, company_id: str) -> dict:
    """
    Map pain points to specific decision-maker roles.

    Returns:
    {
        "role_name": [pain_points],  # e.g. {"Technical Evaluator": ["Scaling", "Integration"]}
    }
    """
    # Get buying committee
    committee_info = analyze_buying_committee(G, company_id)
    role_pain_map = {}

    if not committee_info["decision_makers"]:
        # No decision makers - return all pains for company
        pains = []
        for neighbor in G.neighbors(company_id):
            if G.nodes[neighbor].get("node_type") == "PainPoint":
                pains.append(G.nodes[neighbor].get("label", neighbor))
        return {"Company": pains} if pains else {}

    # Map generic role to pain points (for now, simple heuristic)
    for decision_maker in committee_info["decision_makers"]:
        role = decision_maker["role"]
        # Get all pain points for the company
        pains = []
        for neighbor in G.neighbors(company_id):
            if G.nodes[neighbor].get("node_type") == "PainPoint":
                pains.append(G.nodes[neighbor].get("label", neighbor))

        if pains:
            role_pain_map[role] = pains

    return role_pain_map


# Phase 3: Geographic & Regulatory Analysis

def analyze_compliance_fit(G: nx.Graph, company_id: str, supported_standards: list[str] | None = None) -> dict:
    """
    Analyze whether company's compliance requirements match supported standards.

    Args:
        G: Knowledge graph
        company_id: Company node ID
        supported_standards: List of standards we support (e.g. ["SOC2", "GDPR"])
                            If None, all are assumed supported.

    Returns:
    {
        "requirements": [list of required standards],
        "coverage": float (0.0-1.0, fraction of requirements we support),
        "gaps": [list of unsupported standards],
        "is_compliant": bool (all requirements covered?),
    }
    """
    # Find RegulatoryRequirement nodes connected to this company
    requirements = []
    for neighbor in G.neighbors(company_id):
        if G.nodes[neighbor].get("node_type") == "RegulatoryRequirement":
            requirements.append(G.nodes[neighbor].get("label", neighbor))

    if not requirements:
        return {
            "requirements": [],
            "coverage": 1.0,
            "gaps": [],
            "is_compliant": True,
        }

    # If no supported standards specified, assume all are supported
    if supported_standards is None:
        supported_standards = requirements

    # Calculate coverage
    gaps = [req for req in requirements if req not in supported_standards]
    coverage = 1.0 - (len(gaps) / len(requirements)) if requirements else 1.0
    is_compliant = len(gaps) == 0

    return {
        "requirements": requirements,
        "coverage": round(coverage, 2),
        "gaps": gaps,
        "is_compliant": is_compliant,
    }


def analyze_geographic_segments(
    G: nx.Graph,
    communities: dict[int, list[str]],
    company_scores: list | None = None,
) -> dict:
    """
    Analyze segments by geographic region.

    Returns:
    {
        "by_region": {
            "region_name": {
                "companies": [list],
                "count": int,
                "avg_score": float,
                "requirements": [list of compliance standards],
            }
        },
        "residencies": {
            "residency_code": count,  # e.g. {"EU": 5, "US": 3}
        }
    }
    """
    from .score import ICPScore

    # Convert score_dicts if needed
    score_map = {}
    if company_scores:
        for score in company_scores:
            if isinstance(score, ICPScore):
                score_map[score.company_id] = score.icp_score
            elif isinstance(score, dict):
                score_map[score["company_id"]] = score.get("icp_score", 0)

    by_region = {}
    residencies = {}

    # Iterate through all companies
    for node_id, node_data in G.nodes(data=True):
        if node_data.get("node_type") != "Company":
            continue

        # Get geographic region
        region = node_data.get("geographic_region", "Unknown")
        residency = node_data.get("data_residency", "Unknown")

        # Get compliance requirements
        requirements = []
        for neighbor in G.neighbors(node_id):
            if G.nodes[neighbor].get("node_type") == "RegulatoryRequirement":
                requirements.append(G.nodes[neighbor].get("label", neighbor))

        # Track region
        if region not in by_region:
            by_region[region] = {
                "companies": [],
                "scores": [],
                "requirements": set(),
            }
        by_region[region]["companies"].append(node_data.get("label", node_id))
        by_region[region]["requirements"].update(requirements)
        if node_id in score_map:
            by_region[region]["scores"].append(score_map[node_id])

        # Track residency
        residencies[residency] = residencies.get(residency, 0) + 1

    # Format output
    result_by_region = {}
    for region, data in by_region.items():
        avg_score = sum(data["scores"]) / len(data["scores"]) if data["scores"] else 0
        result_by_region[region] = {
            "companies": data["companies"],
            "count": len(data["companies"]),
            "avg_score": round(avg_score, 2),
            "requirements": sorted(list(data["requirements"])),
        }

    return {
        "by_region": result_by_region,
        "residencies": residencies,
    }
