"""Dictionary-based concept extraction (A + B). NO training: a curated glossary (data/concept_dictionary.csv)
maps phrases (English + French) to ~185 concepts, each concept belongs to ONE module family.
The family is what makes a rule 'cross-module'."""
import re
import unicodedata
import pandas as pd
from src import config as C


def norm(text: str) -> str:
    """lower-case, strip accents, keep letters/digits only; c++ and c# are protected."""
    text = str(text).lower().replace("c++", " cplusplus ").replace("c#", " csharp ")
    text = unicodedata.normalize("NFKD", text)
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    text = re.sub(r"[^a-z0-9]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


class ConceptExtractor:
    def __init__(self, dict_path=C.DICT_PATH):
        d = pd.read_csv(dict_path).fillna("")
        self.dictionary = d
        self.family = dict(zip(d.concept, d.family))
        self.term2concept = {}
        for r in d.itertuples():
            terms = [r.concept] + [s for s in str(r.synonyms).split(";") if s.strip()]
            for t in terms:
                n = norm(t)
                if not n:
                    continue
                if n in self.term2concept and self.term2concept[n] != r.concept:
                    raise ValueError(f"term '{n}' is used by two concepts: {self.term2concept[n]} and {r.concept}")
                self.term2concept[n] = r.concept
        terms = sorted(self.term2concept, key=len, reverse=True)
        pat = "|".join(re.escape(t) for t in terms)
        self.rx = re.compile(r"(?<![a-z0-9])(" + pat + r")(?:s|es)?(?![a-z0-9])")

    def matches(self, text: str):
        """List of (concept, matched_phrase) in order of appearance (with repeats)."""
        out = []
        for m in self.rx.finditer(norm(text)):
            out.append((self.term2concept[m.group(1)], m.group(1)))
        return out

    def extract(self, text: str):
        seen, res = set(), []
        for c, _ in self.matches(text):
            if c not in seen:
                seen.add(c)
                res.append(c)
        return res

    def families(self, concepts):
        return {self.family[c] for c in concepts}


GENERIC_WORDS = set("""course courses student students topics topic include includes including introduces introduction
covers cover covered provides provide basic fundamental concepts principles techniques methods approach approaches
design designed analysis development applications application systems system use used using study studies emphasis
focus focuses laboratory lab lecture project projects practical theory theoretical advanced selected special will
also may one two three well various related issues overview modern new topics""".split())


PEDAGOGIC = set("""course courses student students introduce introduces introduced introduction introductory aims aim
emphasis emphasizes emphasized explores explore examines presents deals discusses addresses offers provide provides
learn learning gain develop develops skills topics topic following description different various real world hands
experience practical case studies placed art knowledge tools offered includes include covered covers cover""".split())


def suggest_new_terms(all_df: pd.DataFrame, extractor: ConceptExtractor, top_n=300, min_df=12):
    """Member A's tool: frequent bigrams/trigrams in courses that already match >=1 concept but are NOT in the dictionary.
    Read the list, keep the real concepts, add them (as synonyms or new concepts) in data/concept_dictionary.csv."""
    from sklearn.feature_extraction.text import CountVectorizer
    d = all_df[all_df.n_concepts >= 1]
    cv = CountVectorizer(ngram_range=(2, 3), stop_words="english", min_df=min_df, binary=True,
                         token_pattern=r"[a-z][a-z\-]{2,}")
    M = cv.fit_transform(d.text_clean.map(norm))
    cnt = pd.Series(M.sum(0).A1, index=cv.get_feature_names_out()).sort_values(ascending=False)
    known = set(extractor.term2concept)
    rows = []
    for term, n in cnt.items():
        words = term.split()
        if term in known or any(w in PEDAGOGIC for w in words) or all(w in GENERIC_WORDS for w in words):
            continue
        if any(k in term for k in known if " " in k and len(k) > 8):      # already contains a known phrase
            continue
        rows.append(dict(candidate=term, n_courses=int(n)))
        if len(rows) >= top_n:
            break
    return pd.DataFrame(rows)
