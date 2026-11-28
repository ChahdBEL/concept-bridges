# Concept dictionary guide (Member A owns; the biggest quality lever of the project)

File: `data/concept_dictionary.csv`, columns `concept, family, synonyms` (synonyms separated by `;`). English and French in the same cell. Accents and capitals are ignored. Plural "s" is handled automatically.

## Module families (a concept belongs to exactly ONE)
PROG programming & OOP | DSA algorithms & data structures | DISC discrete math & graph theory | THEORY theory of computation & compilers | DB databases | AIML AI, machine learning & data mining | STAT probability & statistics | MATH calculus & linear algebra | NET networks & telecom | SYSARCH operating systems & architecture | DIST distributed, parallel & cloud | SEC security & cryptography | SE software engineering | WEB web & mobile | ELEC electronics & signals | POWER power & energy | MECH mechanical & civil | PHYS physics | GRAPHICS_HCI graphics & HCI | ISBI information systems & BI.
The family is what makes a link "cross-module". A new family needs a group decision (DECISIONS #20).

## Rules for a good entry
1. **A phrase must almost always mean the concept.** Good: `relational algebra`, `shortest path`, `public key cryptography`. Bad (ambiguous bare words): `security`, `structures`, `materials`, `processes`, `systems`, `network`, `learning`, `design`, `analysis`, `model`, `power`, `energy`, `reporting`, `requirements`.
2. Prefer 2-3 word phrases. Single words are allowed only when unambiguous (`sql`, `python`, `cryptography`, `kinematics`).
3. A term can belong to ONE concept only; the loader raises an error otherwise (good: it protects you).
4. Add French synonyms for ESI (`bases de donnees`, `systemes d exploitation`, `reseaux informatiques`).
5. If two concepts are really the same idea, merge them (we merged `regression analysis` into `regression` because they created a trivial cross-family link).
6. Do not add a concept just to have more rules: each concept must be present in >= 8 courses to survive (config MIN_CONCEPT_COUNT).

## Workflow (30 minutes per round)
1. `make run`, open `results/suggested_terms.csv` (frequent phrases the dictionary does not know, in relevant courses).
2. Pick real concepts or synonyms. Check how a phrase behaves: 
   ```python
   from src.concepts import ConceptExtractor
   ce = ConceptExtractor(); print(ce.matches("your sentence here"))
   ```
3. Look at 10 real descriptions containing the phrase (search `artifacts/courses_slim.csv.gz` or the raw table) to make sure it is not ambiguous.
4. Edit the CSV, write one line in `docs/dictionary_changelog.md`, run `make test` and `make run`.
5. B reviews the changes in the pull request and the effect on `results/audit.csv`, number of transactions, and top rules.

## Quality check by humans (Mon 30 Nov and Tue 1 Dec)
`python scripts/make_rating_sheet.py` creates `results/human_rating_template.csv` (60 top links, random order, scores hidden). Each member rates ALONE in their column: **2** = meaningful and useful for a student, **1** = true but obvious, **0** = wrong or meaningless. Save as `results/human_rating_filled.csv`, then `python scripts/summarize_ratings.py`. Report the share of links judged meaningful and the agreement between raters. If the share of "0" is above about 25%, fix the dictionary (ambiguous words first) and rate again with a new sheet.
