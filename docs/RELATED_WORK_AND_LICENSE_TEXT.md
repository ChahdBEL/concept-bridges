# Related work and licence text (verify each reference by opening it before you cite it)

## Related work paragraph (adapt, keep honest)
Concept graphs and prerequisite relations have been learned from course descriptions of several universities (Yang et al., "Concept Graph Learning from Educational Data", WSDM 2015). Curriculum knowledge graphs have also been built from textbooks (K12-KGraph, 2026) and, more recently, with large language models. Association-rule mining has been used on educational data, including for curriculum relation discovery. Our work complements these approaches: (i) it uses frequent itemsets and association rules, which are interpretable and need no training; (ii) it mines cross-module links over a multi-institution corpus; (iii) it adds a concept graph for bridge concepts and learning paths; (iv) it uses official prerequisite relations only as a weak, noisy reference to check the ranking, never as training labels; (v) it is deployed as an interactive tool that applies the mined associations to a new course description.

## References (status: found by web search on 27-28 Nov 2026; OPEN and READ the abstract before citing)
1. Yang, Liu, Carbonell, Ma. Concept Graph Learning from Educational Data. WSDM 2015.
2. K12-KGraph: A Curriculum-Aligned Knowledge Graph for Benchmarking and Training Educational LLMs. arXiv 2605.09635.
3. Turaev, John, Aldabet, Awad, Zaki, Shuaib (2026). A Confound-Annotated Multi-Institution Curriculum Dataset with Parsed Prerequisite Logic. Mendeley Data / Data in Brief. https://data.mendeley.com/datasets/fs2hvkps7z
4. Agrawal and Srikant. Fast algorithms for mining association rules (VLDB 1994) - Apriori.
5. Han, Pei, Yin. Mining frequent patterns without candidate generation (SIGMOD 2000) - FP-Growth.
6. Raschka. MLxtend: Providing machine learning and data science utilities (JOSS 2018).
7. Adamic and Adar. Friends and neighbors on the web (Social Networks 2003).
8. Guimera and Amaral. Functional cartography of complex metabolic networks (Nature 2005) - participation coefficient.
9. Bouma. Normalized (pointwise) mutual information in collocation extraction (2009) - NPMI.
Items 4-9 are classic references we know; still check the exact title/year in Google Scholar before writing the bibliography.

## Attribution text (app sidebar, README, report)
Contains data from: Turaev, S., John, M., Aldabet, S., Awad, M., Zaki, N., Shuaib, K. (2026). A Confound-Annotated Multi-Institution Curriculum Dataset with Parsed Prerequisite Logic. Mendeley Data (CC BY 4.0). Course descriptions belong to the source universities. Changes made: filtered, deduplicated, concepts extracted, association statistics computed.
