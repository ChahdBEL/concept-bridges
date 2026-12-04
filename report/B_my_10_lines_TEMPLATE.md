# My 10 lines (Member B). Reword each line in my own words before the presentation; read aloud without looking.

1. Support of a concept is the share of courses whose description contains it: count(concept) / number of courses.
2. Support of a pair is the share of courses that contain both concepts, for example 10 courses out of 1,000 gives 0.01.
3. Confidence of A -> B is supp(A, B) / supp(A): of the courses that teach A, the share that also teach B. It is not symmetric because the denominator changes: conf(databases -> database design) = XX but conf(database design -> databases) = YY. (Fill XX and YY from artifacts/pairs.csv, columns conf_a_to_b and conf_b_to_a.)
4. Lift above 1 means A and B appear together more often than if they were independent; lift equal to 1 means no association (example: lift 5 = five times more than chance).
5. Lift is dangerous for rare pairs because a pair seen in only 7 or fewer courses can reach a huge lift (about 121 in our data) from pure noise, so we never rank by lift alone.
6. PMI measures how much more likely two concepts are together than separately, on a log scale; NPMI divides it by -log p(A, B) so the value always lies in [-1, 1] and rare pairs are no longer rewarded.
7. precision@k is the share of the k top-ranked concept pairs that are prerequisite-linked in the weak reference.
8. The base rate is the precision of a random pair from the same pool, and lift_over_random = precision@k / base rate; above 1 means better than random.
9. The frequency-matched base rate answers "is it just frequency?": it compares each top pair with pool pairs of similar co-occurrence count, so a method that only ranks by count scores about 1.
10. This is a ranking check against a weak reference and not classification, because no model is fitted or predicts a class: the prerequisites never build transactions or train anything, they only serve to score a ranking made by unsupervised statistics.
