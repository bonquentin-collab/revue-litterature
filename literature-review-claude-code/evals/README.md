# Évaluations

Un petit jeu fixe de cas réels dont la bonne réponse est connue d'avance : des défauts plantés qu'un agent doit repérer, un arrêt qu'il doit marquer, un aiguillage qu'il doit réussir. Il sert à une seule chose : ne garder une modification d'un agent, d'une commande ou d'un modèle que si elle ne fait pas baisser le score.

## Utilisation

1. Avant la modification : `/run-evals before "description de la modification"`.
2. Faire la modification.
3. Après : `/run-evals after "même description"`.
4. Garder la modification seulement si le score n'a pas baissé et qu'aucun cas n'a perdu de critère.

Chaque cas est lancé deux fois (un résultat unique ne prouve rien). Chaque exécution est conservée dans `runs/` et résumée sur une ligne de `results.jsonl`, ce qui permet de rejouer un échec.

## Contenu

- `cases.json` : les cas, l'agent visé, la consigne et les critères oui/non.
- `fixtures/<cas>/` : les fichiers d'entrée de chaque cas (données synthétiques, marquées comme telles).
- `runs/` et `results.jsonl` : créés par `/run-evals`.

Les évaluations ne touchent jamais aux vraies données (`.claude/data/`) et n'envoient aucun e-mail.

Pour ajouter un cas : partir d'un vrai échec observé, écrire l'entrée dans `fixtures/`, et des critères vérifiables par oui ou par non.
