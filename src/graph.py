"""Concept graph, bridge concepts, learning paths (B owns this file). No clustering: only centrality and shortest paths."""
import numpy as np
import networkx as nx
import pandas as pd
from src import config as C


def build_graph(pairs: pd.DataFrame, family: dict, min_npmi=C.GRAPH_MIN_NPMI, min_count=C.GRAPH_MIN_COUNT):
    p = pairs[(pairs.npmi >= min_npmi) & (pairs["count"] >= min_count)]
    G = nx.Graph()
    for c, f in family.items():
        G.add_node(c, family=f)
    for r in p.itertuples():
        G.add_edge(r.a, r.b, weight=float(r.npmi), count=int(r.count), lift=float(r.lift),
                   dist=float(max(1.0 - r.npmi, 0.05)))
    G.remove_nodes_from([n for n in list(G.nodes) if G.degree(n) == 0])
    return G


def participation(G, node):
    """Guimera-Amaral participation coefficient on the families of the neighbours (0 = all neighbours in one family)."""
    nb = list(G[node])
    if not nb:
        return 0.0
    w = np.array([G[node][m]["weight"] for m in nb])
    fam = pd.Series([G.nodes[m]["family"] for m in nb])
    share = pd.Series(w).groupby(fam.values).sum() / w.sum()
    return float(1 - (share ** 2).sum())


def concept_metrics(G):
    pr = nx.pagerank(G, weight="weight")
    bt = nx.betweenness_centrality(G, weight="dist", normalized=True)
    rows = []
    for n in G.nodes:
        rows.append(dict(concept=n, family=G.nodes[n]["family"], degree=G.degree(n),
                         pagerank=pr[n], betweenness=bt[n], participation=participation(G, n)))
    df = pd.DataFrame(rows)
    # bridge score = average of the percentile ranks of betweenness and participation (needs degree >= 3)
    df["bridge_score"] = (df.betweenness.rank(pct=True) + df.participation.rank(pct=True)) / 2
    df.loc[df.degree < 3, "bridge_score"] = 0.0
    return df.sort_values("bridge_score", ascending=False).reset_index(drop=True)


def adamic_adar_scores(G, pairs_df):
    """Adamic-Adar score for each (a, b) row of pairs_df (nodes absent from G get 0)."""
    out = []
    for a, b in zip(pairs_df.a, pairs_df.b):
        if a in G and b in G:
            common = set(G[a]) & set(G[b])
            out.append(sum(1.0 / np.log(max(G.degree(z), 2)) for z in common))
        else:
            out.append(0.0)
    return np.array(out)


def learning_path(G, source, target):
    """Cheapest path (edge cost = 1 - npmi). Returns list of concepts or [] when no path exists."""
    try:
        return nx.dijkstra_path(G, source, target, weight="dist")
    except (nx.NetworkXNoPath, nx.NodeNotFound):
        return []
