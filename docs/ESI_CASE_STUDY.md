# ESI case study (optional, Member C; do it only after the core is frozen on Tue 1 Dec)

Goal: show the tool on OUR school: for each ESI module, which concepts of other modules are linked to it, using the associations mined on the other universities.

## Steps
1. On a laptop with internet, open `scripts/esi_scraper.ipynb`, run top to bottom (cells 1-6). It reads https://talents.esi.dz/scolar/catalogue_programme/ , downloads the programme pages/PDFs, parses the module sheets and writes `data/modules.csv` in the notebook folder.
   Copy it to `data/esi/modules.csv` (columns: programme, source, code_ue, module, credits, semestre, prerequis, objectifs, contenu).
2. Look at cell 5 (three random parsed modules). If titles or prerequisites look wrong, adjust the regex constants at the top of cell 4 (RX_OBJ, RX_CONT, RX_PRE, RX_TITLE). The official sheets have OBJECTIFS, CONTENU, Pre-requis, credits.
3. Keep ONE version of each programme (the notebook deduplicates by module title; 1CP / 1CP2010 / 1CPI2009 are versions of the same year).
4. `python scripts/esi_case_study.py` -> `results/esi_module_links.csv` (module, concepts found, suggested links) and `results/esi_validation.csv` (precision@k of the Gulf-mined link score against ESI prerequisite edges found by title matching).
5. Report: number of modules, share with >= 2 concepts, 3 examples (e.g. Bases de donnees, Theorie des graphes, Systemes repartis), and the validation only if at least 20 prerequisite edges were found (otherwise say "anecdotal").

## Be honest in the report
Data scraped from a public school page, used for an academic project; module sheets differ in quality; the French dictionary coverage is smaller than English; the validation is small.
If the site cannot be scraped, type 5 module descriptions by hand and show them in the app (Analyze a course page). That is still a valid local demonstration.
