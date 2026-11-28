# Checklist (tick before saying "done")

## Course requirements (the professor's 8 points)
- [ ] 1 Application based on association / weak supervision; NO clustering, NO classification anywhere (code, text, slides)
- [ ] 2 Dataset(s) found and cited (Mendeley CC BY 4.0; ESI optional)
- [ ] 3 Preprocessing adapted to the domain with BEFORE/AFTER figures (Fig 1-5)
- [ ] 4 Several training runs: 3 algorithms x 4 supports, 8 scoring methods, 4 ablations, leave-one-university-out
- [ ] 5 Deployed app that predicts on a NEW description (English and French tested)
- [ ] 6 Report: theory, before/after plots, comparative study, best model and the selection criteria
- [ ] 7 Report uploaded on Moodle by ONE member
- [ ] 8 PPTX + Jupyter notebook (runs top to bottom) + live app

## Number hygiene
- [ ] Every number in the report appears in a notebook output or a file of `results/`
- [ ] support, confidence in [0,1]; NPMI in [-1,1]; precision in [0,1]; base rate reported next to every precision
- [ ] No leakage: prerequisite edges never used for transactions; leave-one-university-out removes the held-out university from mining
- [ ] Starter numbers replaced by YOUR numbers after your final `make run`
- [ ] The weak results (lift, NPMI) are reported, not hidden

## Wording
- [ ] Never: classifier, trained on prerequisites, clustering, community detection, "first ever"
- [ ] Use: weak reference, ranking check, "applies the mined associations to a new description", "we extend and compare"
- [ ] Limits stated: short descriptions, dictionary-dependent, noisy prerequisites, Gulf-heavy data, "taught together" is not "prerequisite of"

## Repository and app
- [ ] `make test` passes; `make run` reproduces results; notebooks 01-06 run from a fresh kernel
- [ ] `requirements.txt` installs on a clean environment; README is accurate
- [ ] App URL works in a private window; local fallback works; backup video and screenshots exist
- [ ] Licence: attribution in app sidebar, README and report

## Oral
- [ ] Each member can explain the whole pipeline and answer docs/EXAMINER_QA.md
- [ ] Speaking parts assigned; timed under 12 minutes; demo script rehearsed twice
