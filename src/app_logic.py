"""All the logic of the web app (C owns this file). The app NEVER mines: it reads the files in artifacts/ and results/.
A new course description goes through exactly the same cleaning + dictionary extraction as the training data,
then the precomputed association statistics are applied to it."""
import json
import numpy as np
import pandas as pd
import networkx as nx
from pathlib import Path
from src import config as C
from src.cleaning import clean_description
from src.concepts import ConceptExtractor
from src.graph import build_graph, learning_path

FAMILY_NAMES = {
    "PROG": "Programming & OOP", "DSA": "Algorithms & data structures", "DISC": "Discrete math & graph theory",
    "THEORY": "Theory of computation & compilers", "DB": "Databases & data management",
    "AIML": "AI, machine learning & data mining", "STAT": "Probability & statistics",
    "MATH": "Calculus & linear algebra", "NET": "Networks & telecom", "SYSARCH": "Operating systems & architecture",
    "DIST": "Distributed, parallel & cloud", "SEC": "Security & cryptography", "SE": "Software engineering",
    "WEB": "Web & mobile", "ELEC": "Electronics & signals", "POWER": "Power & energy",
    "MECH": "Mechanical & civil engineering", "PHYS": "Physics", "GRAPHICS_HCI": "Graphics & HCI",
    "ISBI": "Information systems & BI",
}
FAMILY_COLORS = {
    "PROG": "#1f77b4", "DSA": "#17becf", "DISC": "#9467bd", "THEORY": "#8c564b", "DB": "#2ca02c",
    "AIML": "#d62728", "STAT": "#ff7f0e", "MATH": "#bcbd22", "NET": "#e377c2", "SYSARCH": "#7f7f7f",
    "DIST": "#393b79", "SEC": "#e6550d", "SE": "#637939", "WEB": "#843c39", "ELEC": "#3182bd",
    "POWER": "#fd8d3c", "MECH": "#31a354", "PHYS": "#756bb1", "GRAPHICS_HCI": "#c51b8a", "ISBI": "#636363",
}


class Engine:
    def __init__(self, art_dir=C.ART, res_dir=C.RES):
        art, self.res_dir = Path(art_dir), Path(res_dir)
        self.extractor = ConceptExtractor(art / "concept_dictionary.csv")
        self.family = self.extractor.family
        self.pairs = pd.read_csv(art / "pairs.csv")
        self.rules = pd.read_csv(art / "rules.csv")
        self.metrics = pd.read_csv(art / "concept_metrics.csv").set_index("concept")
        self.courses = pd.read_csv(art / "courses_slim.csv.gz")
        self.courses["concept_set"] = self.courses.concepts.fillna("").map(lambda s: set(s.split("|")) if s else set())
        self.card = json.loads((art / "model_card.json").read_text())
        self.pair_map = {frozenset((r.a, r.b)): r for r in self.pairs.itertuples()}
        self.G = build_graph(self.pairs, self.family)
        self.concepts = sorted(c for c in self.family if c in set(self.pairs.a) | set(self.pairs.b))
        self.min_lift = C.MIN_LIFT

    # ---------- helpers ----------
    def fam_name(self, concept):
        return FAMILY_NAMES.get(self.family.get(concept, ""), "?")

    def result_table(self, name):
        p = self.res_dir / name
        return pd.read_csv(p) if p.exists() else None

    def pair(self, a, b):
        return self.pair_map.get(frozenset((a, b)))

    def evidence_courses(self, a, b, n=4):
        m = self.courses[self.courses.concept_set.map(lambda s: a in s and b in s)]
        m = m.sort_values("institution").drop_duplicates(["institution", "title"])
        return m.head(n)[["institution", "code", "title", "snippet"]]

    # ---------- new description ----------
    def analyze_text(self, text):
        cleaned = clean_description(text)
        found = self.extractor.matches(cleaned)
        concepts, phrases = [], {}
        for c, ph in found:
            if c not in phrases:
                concepts.append(c); phrases[c] = set()
            phrases[c].add(ph)
        known = [c for c in concepts if c in self.concepts]
        return dict(cleaned=cleaned, concepts=concepts, phrases=phrases, known=known)

    def suggest(self, concepts, top_n=C.APP_TOP_N, min_count=C.APP_MIN_COUNT, min_lift=None, exclude_present_families=True):
        """Concepts of OTHER module families that are strongly associated with the given ones (not already present)."""
        min_lift = self.min_lift if min_lift is None else min_lift
        S = set(concepts)
        present = {self.family[c] for c in S}
        agg = {}
        for a in S:
            for b in self.concepts:
                if b in S or self.family[b] == self.family[a]:
                    continue
                if exclude_present_families and self.family[b] in present:
                    continue
                r = self.pair(a, b)
                if r is None or not r.cross or r.count < min_count or r.lift < min_lift:
                    continue
                agg.setdefault(b, []).append((a, r))
        rows = []
        for b, lst in agg.items():
            best = max(lst, key=lambda x: x[1].link_score)
            # noisy-OR: several independent supporting concepts raise the score without saturating at exactly 1
            score = 1 - float(np.prod([1 - 0.8 * r.link_score for _, r in lst]))
            rows.append(dict(concept=b, module_family=self.fam_name(b), score=round(score, 3),
                             linked_through=", ".join(sorted({a for a, _ in lst})),
                             courses_with_both=int(best[1].count), lift=round(best[1].lift, 1),
                             confidence=round(max(best[1].conf_a_to_b, best[1].conf_b_to_a), 2),
                             prerequisite_edges=int(0 if pd.isna(best[1].n_pre) else best[1].n_pre),
                             best_pair=f"{best[0]} + {b}"))
        return pd.DataFrame(rows).sort_values("score", ascending=False).head(top_n).reset_index(drop=True) if rows else pd.DataFrame()

    # ---------- student with several modules ----------
    def links_between(self, concepts, min_count=C.APP_MIN_COUNT):
        rows = []
        cs = list(concepts)
        for i in range(len(cs)):
            for j in range(i + 1, len(cs)):
                r = self.pair(cs[i], cs[j])
                if r is not None and r.count >= min_count and r.lift >= self.min_lift:
                    rows.append(dict(concept_a=cs[i], concept_b=cs[j], link_score=round(r.link_score, 3),
                                     courses_with_both=int(r.count), lift=round(r.lift, 1),
                                     cross_module=bool(r.cross)))
        return pd.DataFrame(rows).sort_values("link_score", ascending=False).reset_index(drop=True) if rows else pd.DataFrame()

    def connectors(self, concepts, top_n=10):
        """Concepts that connect several of the student's concepts (the 'forgotten links')."""
        S = set(concepts)
        rows = []
        for b in self.concepts:
            if b in S:
                continue
            links = []
            for a in S:
                r = self.pair(a, b)
                if r is not None and r.count >= C.APP_MIN_COUNT and r.lift >= self.min_lift:
                    links.append((a, r.link_score))
            if len(links) >= 2:
                rows.append(dict(concept=b, module_family=self.fam_name(b), connects=", ".join(a for a, _ in links),
                                 n_connected=len(links), score=round(sum(s for _, s in links) / len(links), 3)))
        df = pd.DataFrame(rows)
        return df.sort_values(["n_connected", "score"], ascending=False).head(top_n).reset_index(drop=True) if len(df) else df

    def path(self, a, b):
        p = learning_path(self.G, a, b)
        steps = []
        for u, v in zip(p, p[1:]):
            r = self.pair(u, v)
            steps.append(dict(from_concept=u, to_concept=v, courses_with_both=int(r.count) if r else 0,
                              link_score=round(r.link_score, 3) if r else None))
        return p, pd.DataFrame(steps)

    # ---------- concept explorer ----------
    def neighbours(self, concept, top_n=15, cross_only=True):
        m = self.pairs[(self.pairs.a == concept) | (self.pairs.b == concept)].copy()
        m["other"] = np.where(m.a == concept, m.b, m.a)
        m["fam_other"] = m.other.map(self.fam_name)
        if cross_only:
            m = m[m.cross]
        m = m.sort_values("link_score", ascending=False).head(top_n)
        return m[["other", "fam_other", "count", "lift", "npmi", "link_score", "n_pre"]].reset_index(drop=True)

    def rules_for(self, concepts, top_n=10):
        S = set(concepts)
        if not len(self.rules):
            return self.rules
        keep = self.rules.antecedent.map(lambda s: set(s.split(" + ")).issubset(S))
        return self.rules[keep].sort_values("lift", ascending=False).head(top_n)

    def ego_figure(self, center, n=10, highlight_path=None):
        """Plotly network of a concept and its strongest neighbours (or a highlighted path)."""
        import plotly.graph_objects as go
        if highlight_path:
            nodes = list(highlight_path)
            for c in highlight_path:
                nodes += [m for m in sorted(self.G[c], key=lambda m: -self.G[c][m]["weight"])[:2] if m in self.G]
            nodes = list(dict.fromkeys(nodes))
            H = self.G.subgraph(nodes)
        else:
            if center not in self.G:
                return go.Figure()
            nb = sorted(self.G[center], key=lambda m: -self.G[center][m]["weight"])[:n]
            H = self.G.subgraph([center] + nb)
        pos = nx.spring_layout(H, seed=C.SEED, weight="weight", k=0.9)
        path_edges = set(zip(highlight_path, highlight_path[1:])) | set(zip(highlight_path[1:], highlight_path)) if highlight_path else set()
        ex, ey, ex2, ey2 = [], [], [], []
        for u, v in H.edges:
            xs, ys = (ex2, ey2) if (u, v) in path_edges else (ex, ey)
            xs.extend([pos[u][0], pos[v][0], None]); ys.extend([pos[u][1], pos[v][1], None])
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=ex, y=ey, mode="lines", line=dict(width=1, color="rgba(150,150,150,.5)"), hoverinfo="none"))
        if ex2:
            fig.add_trace(go.Scatter(x=ex2, y=ey2, mode="lines", line=dict(width=4, color="#e4572e"), hoverinfo="none"))
        fig.add_trace(go.Scatter(
            x=[pos[n][0] for n in H.nodes], y=[pos[n][1] for n in H.nodes], mode="markers+text",
            text=list(H.nodes), textposition="top center",
            marker=dict(size=[26 if n == center else 18 for n in H.nodes],
                        color=[FAMILY_COLORS.get(self.family.get(n, ""), "#999") for n in H.nodes],
                        line=dict(width=1, color="white")),
            hovertext=[f"{n}<br>{self.fam_name(n)}" for n in H.nodes], hoverinfo="text"))
        fig.update_layout(showlegend=False, margin=dict(l=0, r=0, t=10, b=0), height=430,
                          xaxis=dict(visible=False), yaxis=dict(visible=False), plot_bgcolor="rgba(0,0,0,0)")
        return fig
