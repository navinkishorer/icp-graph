"""icpgraph - ICP extraction, scoring, clustering, and reporting."""


def __getattr__(name):
    # Lazy imports so the CLI can install before optional deps are present.
    _map = {
        "extract": ("icpgraph.extract", "extract"),
        "collect_files": ("icpgraph.extract", "collect_files"),
        "build_from_json": ("icpgraph.build", "build_from_json"),
        "build": ("icpgraph.build", "build"),
        "cluster": ("icpgraph.cluster", "cluster"),
        "score_all": ("icpgraph.cluster", "score_all"),
        "cohesion_score": ("icpgraph.cluster", "cohesion_score"),
        "god_nodes": ("icpgraph.analyze", "god_nodes"),
        "surprising_connections": ("icpgraph.analyze", "surprising_connections"),
        "suggest_questions": ("icpgraph.analyze", "suggest_questions"),
        "score_company": ("icpgraph.score", "score_company"),
        "score_all_companies": ("icpgraph.score", "score_all_companies"),
        "score_segments": ("icpgraph.score", "score_segments"),
        "feature_segment_matrix": ("icpgraph.score", "feature_segment_matrix"),
        "generate": ("icpgraph.report", "generate"),
        "to_json": ("icpgraph.export", "to_json"),
        "to_html": ("icpgraph.export", "to_html"),
        "to_svg": ("icpgraph.export", "to_svg"),
        "to_canvas": ("icpgraph.export", "to_canvas"),
        "to_wiki": ("icpgraph.wiki", "to_wiki"),
    }
    if name in _map:
        import importlib
        mod_name, attr = _map[name]
        mod = importlib.import_module(mod_name)
        return getattr(mod, attr)
    raise AttributeError(f"module 'icpgraph' has no attribute {name!r}")
