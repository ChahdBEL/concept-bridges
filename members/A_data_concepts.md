# Member A: Data and concepts

## You own
`src/data_loading.py`, `src/cleaning.py`, `src/concepts.py`, `src/transactions.py`, `data/concept_dictionary.csv`, `docs/dictionary_changelog.md`, notebooks 01 and 02, figures 1-5, report sections 4 and 5 (Data, Preprocessing).

## Why your part decides the quality
The dictionary decides what the project can see. Better concepts = better rules, better evaluation, better demo.

## Day by day (details in docs/PLAN_28NOV_10DEC.md)
- **Sat 28 Nov**: download the two CSV (scripts/00_download_instructions.md); `make run`, `make test`; read notebooks 01 and 02; fill "Verified facts" in docs/DECISIONS.md with YOUR numbers.
- **Sun 29**: dictionary round 1 (>= 40 real concepts/synonyms from `results/suggested_terms.csv`; follow docs/DICTIONARY_GUIDE.md); changelog; `make run`.
- **Mon 30**: dictionary round 2 with candidates from B and C; compare number of transactions before/after; all three rate the 60 links (Checkpoint 1 in the evening).
- **Tue 1 Dec**: final before/after figures; cleaning log; write "Preprocessing" (1 page).
- **Wed 2 - Thu 3**: help B with ablation interpretation; write "Concept extraction" with 10 honest examples (good and bad extractions).
- **Fri 4**: clean run of notebooks 01-02; Checkpoint 2.
- **Sat 5 - Wed 9**: proof-read, cross-review, Q&A drills, rehearsal. **Thu 10**: check the upload.

## You must be able to explain (oral)
1. Why we keep one row per canonical_code and what happens without it (UAEU = 58% of rows).
2. What `clean_description` removes and why (show Fig 3).
3. How a phrase becomes a concept (normalisation, longest match first, plural handling, French synonyms).
4. Why ambiguous bare words are forbidden and two examples of words you rejected.
5. What a transaction is and why a course needs >= 2 concepts.
6. Limits: short descriptions, dictionary dependence, why only about 3.5k of 15k courses become transactions.

## Commands
```bash
make run                      # regenerate everything (about 90 s)
python -c "from src.concepts import ConceptExtractor as C; print(C().matches('your sentence'))"
make test
```

## Checks before "done"
Every new term is unambiguous (checked on 10 real descriptions); no term in two concepts (the loader would raise); changelog line written; `make test` passes; transactions count did not collapse; top rules still readable.

## Starter prompt (paste in your chat)
I am member A (data and concepts) of the Concept Bridges project. Today is <date>. Read the project knowledge. Give me the next step for today only for my tasks (members/A_data_concepts.md), with code that uses src/, and tell me what to paste back and which file to commit. After the solution, ask me 2 questions I must answer in the oral. Do not touch mining, evaluation or app tasks and do not invent numbers.

## Do not
Add words like "security", "structures", "systems" alone; edit config thresholds alone; commit raw data; tune the dictionary to make a metric look good (improve it to make links meaningful, and write why).
