"""Frequent itemsets, association rules, pair statistics (B owns this file)."""
import time
import numpy as np
import pandas as pd
from mlxtend.frequent_patterns import apriori, fpgrowth, association_rules
from src import config as C

ALGOS = {"apriori": apriori, "fpgrowth": fpgrowth}
try:                                   # H-Mine exists only in recent mlxtend versions (>= 0.23.2)
    from mlxtend.frequent_patterns import hmine
    ALGOS["hmine"] = hmine
except ImportError:
    pass
AVAILABLE_ALGORITHMS = [a for a in C.ALGORITHMS if a in ALGOS]


def mine_itemsets(X: pd.DataFrame, algo="fpgrowth", min_support=C.MIN_SUPPORT, max_len=C.MAX_ITEMSET_LEN):
    """Returns (itemsets_df, runtime_seconds)."""
    t = time.perf_counter()
    kw = dict(min_support=min_support, use_colnames=True, max_len=max_len)
    fi = ALGOS[algo](X, **kw)
    return fi, time.perf_counter() - t


def compare_algorithms(X, supports=C.SUPPORT_GRID, algos=None, max_len=C.MAX_ITEMSET_LEN, repeats=3):
    """Runtime (median of `repeats`) and number of itemsets for every algorithm x min_support."""
    rows = []
    algos = algos or AVAILABLE_ALGORITHMS
    for s in supports:
        for a in algos:
            times, n = [], None
            for _ in range(repeats):
                fi, dt = mine_itemsets(X, a, s, max_len)
                times.append(dt); n = len(fi)
            rows.append(dict(algorithm=a, min_support=s, n_itemsets=n, runtime_seconds=float(np.median(times))))
    return pd.DataFrame(rows)


def make_rules(itemsets, n_transactions, family, min_conf=C.MIN_CONFIDENCE, min_lift=C.MIN_LIFT, cross_only=True):
    """Association rules; cross_only keeps rules whose consequent families do not appear in the antecedent."""
    if len(itemsets) == 0:
        return pd.DataFrame()
    try:                                   # mlxtend >= 0.23.2 wants num_itemsets
        r = association_rules(itemsets, num_itemsets=n_transactions, metric="confidence", min_threshold=min_conf)
    except TypeError:
        r = association_rules(itemsets, metric="confidence", min_threshold=min_conf)
    r = r[r.lift >= min_lift].copy()
    r["fam_ante"] = r.antecedents.map(lambda s: {family[c] for c in s})
    r["fam_cons"] = r.consequents.map(lambda s: {family[c] for c in s})
    r["cross_module"] = [a.isdisjoint(c) for a, c in zip(r.fam_ante, r.fam_cons)]
    if cross_only:
        r = r[r.cross_module]
    r["count"] = (r.support * n_transactions).round().astype(int)
    out = pd.DataFrame({
        "antecedent": r.antecedents.map(lambda s: " + ".join(sorted(s))),
        "consequent": r.consequents.map(lambda s: " + ".join(sorted(s))),
        "n_items": r.antecedents.map(len) + r.consequents.map(len),
        "count": r["count"], "support": r.support, "confidence": r.confidence, "lift": r.lift,
        "conviction": r.conviction.replace(np.inf, np.nan), "leverage": r.leverage,
        "fam_antecedent": r.fam_ante.map(lambda s: ",".join(sorted(s))),
        "fam_consequent": r.fam_cons.map(lambda s: ",".join(sorted(s))),
    })
    return out.sort_values(["lift", "count"], ascending=False).reset_index(drop=True)


def pair_table(X: pd.DataFrame, family: dict, min_count=C.MIN_PAIR_COUNT):
    """All concept pairs with their co-occurrence statistics (exact, not thresholded by support).
    npmi = normalised pointwise mutual information in [-1, 1]."""
    M = X.to_numpy(dtype=np.float32)
    n = M.shape[0]
    cnt = M.sum(0)
    co = M.T @ M
    iu, ju = np.triu_indices(M.shape[1], k=1)
    c = co[iu, ju]
    keep = c >= min_count
    iu, ju, c = iu[keep], ju[keep], c[keep]
    names = np.array(X.columns)
    pa, pb, pab = cnt[iu] / n, cnt[ju] / n, c / n
    pmi = np.log(pab / (pa * pb))
    df = pd.DataFrame({
        "a": names[iu], "b": names[ju], "count": c.astype(int),
        "count_a": cnt[iu].astype(int), "count_b": cnt[ju].astype(int),
        "conf_a_to_b": c / cnt[iu], "conf_b_to_a": c / cnt[ju],
        "lift": pab / (pa * pb), "pmi": pmi, "npmi": pmi / (-np.log(pab)),
    })
    df["fam_a"] = df.a.map(family)
    df["fam_b"] = df.b.map(family)
    df["cross"] = df.fam_a != df.fam_b
    return df.sort_values("npmi", ascending=False).reset_index(drop=True)
