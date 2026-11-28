# Presentation (PPTX 12-14 slides, 10-12 minutes) and live demo

| # | Slide | Content | Speaker | min |
|---|---|---|---|---|
| 1 | Title | Concept Bridges, team, supervisor | C | 0.3 |
| 2 | Problem | "I studied graph theory, databases, data mining... but how do they connect?" | C | 1 |
| 3 | Idea and constraints | Association rules + concept graph; no clustering, no classification; what is new | C | 1 |
| 4 | Data | Mendeley corpus numbers (Fig 1); ESI | A | 1 |
| 5 | Preprocessing | Fig 3 (boilerplate removed) + dictionary idea + French | A | 1.5 |
| 6 | Transactions | One course = a set of concepts; example; Fig 4/5 | A | 0.7 |
| 7 | Mining | Support/confidence/lift in one picture; 3 algorithms, runtime (Fig 7); top cross-module rules | B | 1.5 |
| 8 | Graph | Bridge concepts, path example (Fig 10) | B | 1 |
| 9 | Validation | Weak reference idea; Fig 8; leave-one-university-out Fig 9; human rating | B | 1.5 |
| 10 | Best model | Selection criteria and the honest finding (lift/NPMI not better than random) | B | 0.8 |
| 11 | LIVE DEMO | see script | C | 2.5 |
| 12 | Limits and future work | Short descriptions, dictionary, noisy prerequisites | C | 0.7 |
| 13 | Conclusion + questions | | all | 0.5 |

## Demo script (2.5 minutes, rehearse twice)
1. Home page (10 s): numbers.
2. **Analyze a course** with the "Database course" example (60 s): concepts found -> top suggestions (machine learning, data science, information systems...) -> open evidence: real courses where both concepts meet.
3. Paste a FRENCH ESI-style description (40 s): "Ce module presente la theorie des graphes, les structures de donnees..." -> same tool, French.
4. **My modules**: graph theory, databases, data mining, distributed systems (40 s): bridge concepts and a learning path.
5. Finish with one honest limit shown on screen: "Low evidence" message on a vague text (10 s).

## Backup (prepare Mon 7 Dec)
`slides/backup/`: 2-3 minute screen recording + screenshots of every page; the app also runs locally (`make app`). Put the PDF of the slides on a USB key and on email.

## Rules
No slide with more than 6 lines; every figure has a one-sentence takeaway; each member can answer on every slide; do not read the slides.
