# Getting the data (member A, Day 1, 10 minutes)

1. Open the dataset page: https://data.mendeley.com/datasets/fs2hvkps7z
   (title: "A Confound-Annotated Multi-Institution Curriculum Corpus with Parsed Prerequisite Logic", CC BY 4.0).
2. Download the dataset (zip). Unzip it.
3. Copy these two files into `data/raw/` of the repo:
   - `courses.csv`  (about 34 MB)
   - `prereq_edges.csv`  (about 3 MB)
   They are git-ignored on purpose (size + licence). Everybody downloads them once.
4. Check: `python -c "import pandas as pd; print(pd.read_csv('data/raw/courses.csv', usecols=['institution']).institution.nunique())"`
   must print 13.
5. Run `make run` (about 90 seconds). It must finish without error and create files in `artifacts/` and `results/`.
6. Write in docs/DECISIONS.md section "Verified facts": number of courses, number of universities, date you downloaded.

If the Mendeley page is slow or blocked: ask a teammate to send the two files; the numbers above must match.
