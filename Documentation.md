# TP final

## Mise en place des outils

Dans un premier temps, j'ai créé requirements-dev.txt afin de mettre en place les dépendances pour les tests.
Sur ce projet, requirements.txt contiens les dépendances de productions, ce ne serait pas pertinent de les ajouter sur le serveur.

Ensuite, en m'aidant de l'IA, j'ai ajouté `pyproject.toml` à la racine. C'est le fichier standard
lu par ruff et coverage, ce qui permet d'avoir un unique fichier de configuration.
- **ruff** vérifie le style et détecte les erreurs courantes (linter).
- **coverage** mesure les parties du code exécutées par les tests.

## Linter

En utilisant ``ruff check .``, on détecte les erreurs, en deux catégories :
- Les erreurs courantes, corrigées avec ``ruff check --fix .``
- Les erreurs plus avancées, indiquées mais à corriger à la main

## Tests

J'ai choisi de faire des tests supplémentaires sur les combats.
Les tests se trouvent dans combat/tests_complementaires.py

1. **test_defaite_puis_combat_termine** – Le joueur n'a qu'un Pokémon avec 1 PV face à un adversaire
   plus rapide : l'adversaire attaque en premier et le met K.O. On vérifie que la défaite est déclarée,
   puis qu'un combat terminé refuse toute nouvelle action.

2. **test_egalite_de_vitesse_tiree_au_sort** – Quand les deux Pokémon ont la même vitesse, l'ordre
   d'attaque est tiré au sort. Sur 30 combats, chacun avec une graine fixe (`random.Random(graine)`),
   on vérifie que chaque camp commence au moins une fois. Grâce aux graines, le test est reproductible :
   il donne toujours le même résultat.

3. **test_lutte_si_aucune_attaque** – Un Pokémon sans attaque offensive (Métamorph) n'a aucune attaque
   dans son équipe. À la préparation du combat, on lui attribue Lutte. Sans cela, sa liste d'attaques
   serait vide, pydantic la refuserait et le combat ne pourrait pas démarrer (erreur 500).

4. **test_formulaire_ne_propose_que_ses_equipes_non_vides** – Le joueur a une équipe avec un Pokémon et
   une équipe vide ; un autre dresseur a aussi une équipe. On vérifie que le formulaire ne propose que la
   première, puis qu'envoyer l'équipe de l'autre dresseur (requête modifiée à la main) ne lance aucun
   combat.



