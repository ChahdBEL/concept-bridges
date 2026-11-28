Objet : Mini-projet ML - validation du sujet "Concept Bridges" (groupe de 3)

Bonjour Dr Dif,

Notre groupe de trois etudiants (le groupe de trois nous a ete confirme) souhaite vous soumettre son sujet de mini-projet pour validation.

Probleme : les etudiants apprennent les concepts module par module (par exemple theorie des graphes, bases de donnees, data mining, systemes repartis) et oublient les liens entre les modules.

Approche (association uniquement, sans classification ni clustering) :
1. chaque cours (description de catalogue) devient une transaction de concepts, extraits avec un dictionnaire de termes (anglais et francais) ;
2. itemsets frequents et regles d'association (Apriori, FP-Growth, H-Mine ; support, confiance, lift) limites aux regles entre modules differents ;
3. graphe de concepts (PMI) avec centralite (PageRank, betweenness) et plus courts chemins pour reveler les concepts "ponts" et des parcours d'apprentissage ;
4. validation faible : les relations de prerequis reelles du jeu de donnees servent uniquement de reference bruitee pour verifier le classement des liens (precision@k par rapport au hasard, validation en laissant une universite de cote). Aucun modele n'est entraine sur ces prerequis.

Donnees : jeu public "A Confound-Annotated Multi-Institution Curriculum Dataset" (Mendeley Data, CC BY 4.0) : 51 858 descriptions de cours, 39 709 relations de prerequis, 13 universites. Une etude de cas locale sur les modules de l'ESI est prevue.

Application (Streamlit, deployee) : l'utilisateur colle la description d'un nouveau cours (ou choisit les concepts de ses modules) et l'application applique les associations extraites pour proposer des liens avec d'autres modules, des concepts ponts et un parcours, avec les preuves associees.

Livrables : notebooks Jupyter, rapport (Moodle), presentation PPTX et application deployee, avant le 10 decembre 2026.

Pourriez-vous nous confirmer que ce sujet, et en particulier l'utilisation des prerequis comme simple reference de validation, respecte le cadre du mini-projet ?

Cordialement,
[Nom 1], [Nom 2], [Nom 3]
Groupe [numero], ESI Sidi Bel Abbes
