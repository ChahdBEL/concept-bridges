"""Courses -> transactions (set of concepts) -> one-hot matrix (A owns this file)."""
import numpy as np
import pandas as pd
from src import config as C
from src.cleaning import clean_series
from src.concepts import ConceptExtractor


def build_transactions(df: pd.DataFrame, extractor: ConceptExtractor, boilerplate_removal=True):
    """Adds columns: text_clean, concepts (list), n_concepts. Returns (df_all, cleaning_log)."""
    df = df.copy()
    text = df.title + ". " + df.description
    if boilerplate_removal:
        df["text_clean"], log = clean_series(text)
    else:
        df["text_clean"], log = text, {}
    df["concepts"] = df.text_clean.map(extractor.extract)
    df["n_concepts"] = df.concepts.str.len()
    return df, log


def onehot(df: pd.DataFrame, min_concepts=C.MIN_CONCEPTS_PER_COURSE, min_count=C.MIN_CONCEPT_COUNT,
           max_frac=C.MAX_CONCEPT_FRACTION):
    """Boolean matrix (rows=courses kept, columns=concepts kept). Returns (X, kept_df).
    Built from a sparse matrix first, so it also works for thousands of candidate terms."""
    import scipy.sparse as sp
    d = df[df.n_concepts >= min_concepts]
    vocab = {}
    rows, cols = [], []
    for r, l in enumerate(d.concepts):
        for c in l:
            rows.append(r); cols.append(vocab.setdefault(c, len(vocab)))
    M = sp.csr_matrix((np.ones(len(rows), dtype=np.int8), (rows, cols)), shape=(len(d), len(vocab)))
    M.data[:] = 1
    cnt = np.asarray(M.sum(0)).ravel()
    names = np.array(sorted(vocab, key=vocab.get))
    ok = (cnt >= min_count) & (cnt <= max_frac * len(d))
    names, M = names[ok], M[:, np.where(ok)[0]]
    keep_set = set(names)
    kept = d.copy()
    kept["concepts"] = [[c for c in l if c in keep_set] for l in kept.concepts]
    kept["n_concepts"] = kept.concepts.str.len()
    rows_ok = (np.asarray(M.sum(1)).ravel() >= min_concepts)
    kept = kept[rows_ok]
    X = pd.DataFrame(M[rows_ok].toarray().astype(bool), index=kept.index, columns=names)
    return X, kept


def tfidf_transactions(df: pd.DataFrame, top_n=8, min_df=15, max_df_frac=0.05, max_terms=300):
    """ABLATION representation: instead of the curated dictionary, each course = its top-N TF-IDF terms (uni/bigrams).
    Returns (X one-hot, kept_df with 'concepts'), family unknown (every pair counts as cross)."""
    from sklearn.feature_extraction.text import TfidfVectorizer
    text = df.text_clean if "text_clean" in df else (df.title + ". " + df.description)
    vec = TfidfVectorizer(ngram_range=(1, 2), stop_words="english", min_df=min_df, max_df=max_df_frac,
                          token_pattern=r"[A-Za-z][A-Za-z\-]{2,}", sublinear_tf=True)
    M = vec.fit_transform(text.fillna(""))
    terms = vec.get_feature_names_out()
    concepts = []
    for i in range(M.shape[0]):
        row = M.getrow(i)
        top = row.indices[row.data.argsort()[::-1][:top_n]]
        concepts.append([terms[j] for j in top])
    from collections import Counter
    freq = Counter(t for l in concepts for t in l)
    allowed = {t for t, _ in freq.most_common(max_terms)}      # same order of magnitude as the dictionary (~170 concepts)
    concepts = [[t for t in l if t in allowed] for l in concepts]
    out = df.copy()
    out["concepts"] = concepts
    out["n_concepts"] = out.concepts.str.len()
    return onehot(out, min_concepts=2, min_count=C.MIN_CONCEPT_COUNT, max_frac=0.25)
