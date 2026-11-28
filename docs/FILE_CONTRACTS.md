# File contracts (what each file contains; do not rename a column without telling the other two)

## artifacts/ (committed, read by the app)
| File | Columns / content |
|---|---|
| `concept_dictionary.csv` | concept, family, synonyms (semicolon separated, English + French) |
| `pairs.csv` | a, b, count, count_a, count_b, conf_a_to_b, conf_b_to_a, lift, pmi, npmi, fam_a, fam_b, cross, s_count, s_lift, s_npmi, s_conf, s_lift_x_logcount, s_adamic_adar, s_fusion, s_aa_count, n_pre, edge_lift, link_score (= s_aa_count) |
| `rules.csv` | antecedent, consequent (items joined by " + "), n_items, count, support, confidence, lift, conviction, leverage, fam_antecedent, fam_consequent |
| `concept_metrics.csv` | concept, family, degree, pagerank, betweenness, participation, bridge_score |
| `courses_slim.csv.gz` | course_id, institution, code, title, subject, edition, concepts ("a|b|c"), snippet (first 320 characters) |
| `model_card.json` | audit numbers, counts, best method, config snapshot |

## results/ (committed, every number in the report comes from here)
`audit.csv`, `cleaning_log.csv`, `algo_comparison.csv` (algorithm, min_support, n_itemsets, runtime_seconds), `rules_cross_module.csv`, `eval_global.csv` (method, k, precision, base_rate, lift_over_random, n_positive_in_pool, ci_low, ci_high), `eval_louo.csv` and `eval_louo_summary.csv`, `ablations.csv`, `temporal_stability.csv`, `temporal_pairs.csv`, `concept_metrics.csv`, `suggested_terms.csv`, `human_rating_template.csv` -> `human_rating_filled.csv` -> `human_rating_summary.csv`, optional `esi_module_links.csv`, `esi_validation.csv`.

## data/
`raw/courses.csv`, `raw/prereq_edges.csv` (NOT committed). `esi/modules.csv` (programme, source, code_ue, module, credits, semestre, prerequis, objectifs, contenu). `concept_dictionary.csv` (committed, edited by A).

## figures/
`fig01_...` to `fig12_...` produced by `src/plots.py`. Never edit a figure by hand; change the code and re-run.

## Method names in tables
`s_count` raw co-occurrence, `s_lift`, `s_npmi`, `s_conf`, `s_lift_x_logcount`, `s_adamic_adar`, `s_fusion`, `s_aa_count` (FINAL = Adamic-Adar + count).
