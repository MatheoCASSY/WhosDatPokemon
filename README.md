# WhosDatPokemon

Pokédex web des **386 Pokémon des générations 1 à 3**, avec comptes, équipes de 5 Pokémon et combats contre une IA.

## Démarrer le projet

### Prérequis

- Python 3.12 ou plus récent
- Git
- (optionnel) Docker et Docker Compose

### Installation locale

```bash
git clone https://github.com/MatheoCASSY/WhosDatPokemon.git
cd WhosDatPokemon
python -m venv .venv
source .venv/bin/activate          # Windows : .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env               # Windows : copy .env.example .env
python manage.py migrate
python manage.py seed
python manage.py runserver
```

Le site est disponible sur <http://127.0.0.1:8000>.

### Avec Docker (conteneur de développement)

```bash
docker compose up --build
```

Le conteneur applique les migrations, lance le seed puis démarre le serveur sur <http://localhost:8000>. Le code est monté en volume : toute modification est prise en compte sans reconstruire l'image.

## Technologies utilisées et pourquoi

| Technologie | Rôle | Pourquoi |
|---|---|---|
| **Python 3.12** | Langage | Langage du cours. |
| **Django 6.1** | Framework web | ORM, authentification, sessions, formulaires, templates et admin dans un seul outil : pas besoin d'assembler plusieurs bibliothèques. |
| **SQLite** | Base de développement | Aucune installation, un simple fichier. |
| **MariaDB** (via PyMySQL) | Base de production | Serveur de base déjà en place sur l'hébergement ; PyMySQL est écrit en Python pur, donc rien à compiler. |
| **requests** | Appels HTTP | Récupération des données de [PokéAPI](https://pokeapi.co/). |
| **Pydantic v2** | Validation typée | Chaque réponse de PokéAPI est validée par un schéma avant d'être enregistrée ; l'état d'un combat est un modèle typé, vérifié à chaque relecture de la session. |
| **bcrypt** | Hachage des mots de passe | Algorithme lent et salé, résistant au brute-force ; activé comme hasheur par défaut de Django. |
| **Bootstrap 5** (CDN) | Interface | Rendu propre et responsive sans outil de build front. |
| **python-dotenv** | Configuration | Lecture du fichier `.env` (mode dev/prod, accès base, clé secrète). |
| **WhiteNoise + Gunicorn** | Production | Gunicorn sert l'application, WhiteNoise sert les fichiers statiques : pas de serveur web supplémentaire. |
| **Docker Compose** | Développement | Lancer le projet sans installer Python. |

## Fonctionnalités

| Page | Adresse |
|---|---|
| Pokédex : grille des 386 Pokémon, recherche par nom ou numéro, filtre par type | `/` |
| Fiche d'un Pokémon : image, types, taille, poids, stats de base, talents, attaques, précédent / suivant, ajout à une équipe | `/pokemon/<numéro>/` |
| Types et table des efficacités | `/types/` |
| Attaques : recherche, filtre par type et par catégorie | `/attaques/` |
| Talents : recherche par nom ou effet | `/talents/` |
| Inscription (avec code d'invitation), connexion, déconnexion | `/compte/inscription/`, `/compte/connexion/` |
| Mon compte : informations et équipes | `/compte/` |
| Codes d'invitation (administrateurs) | `/compte/codes/` |
| Mes équipes : création, liste | `/equipes/` |
| Gestion d'une équipe : renommer, retirer un Pokémon, supprimer | `/equipes/<id>/` |
| Gestion d'un Pokémon de l'équipe : surnom, niveau, talent, 4 attaques, IV et EV, stats calculées | `/equipes/membre/<id>/` |
| Combat | `/combat/` |

### Choix réalisés

- **Données** : la commande `python manage.py import_pokeapi` interroge PokéAPI une seule fois (types, 76 talents, 354 attaques, 386 Pokémon, noms en français) et enregistre tout en base. Le site ne fait ensuite plus aucun appel réseau. Le résultat est fourni dans `pokedex/fixtures/pokedex.json`, chargé par le seed.
- **Comptes** : modèle utilisateur personnalisé avec un rôle (`admin` ou `dresseur`). L'inscription exige un **code d'invitation** à usage unique, que seuls les administrateurs peuvent générer. Les mots de passe sont hachés avec bcrypt, la connexion est bloquée 15 minutes après 5 échecs, les sessions Django sont protégées (cookies `HttpOnly`, `Secure` et `SameSite` en production).
- **Équipes** : 5 Pokémon maximum. À l'ajout, les 4 attaques offensives les plus fortes (en privilégiant le type du Pokémon) sont choisies automatiquement et restent modifiables. Les IV (0 à 31) et EV (0 à 252, 510 au total) se règlent dans la page du Pokémon de l'équipe ; les stats suivent la formule officielle de la 3ᵉ génération (sans nature).
- **Combat** : joueur contre IA, tour par tour.
  - À chaque tour, le joueur choisit une attaque ou change de Pokémon.
  - Le plus rapide attaque en premier ; un changement passe toujours avant l'attaque adverse.
  - Dégâts = formule de la 3ᵉ génération : niveau, attaque / défense (physique) ou attaque spé. / défense spé. (spéciale), puissance, STAB ×1,5, efficacité des types (×0 à ×4), variation aléatoire de 85 à 100 %, précision de l'attaque.
  - L'IA joue l'attaque qui fait le plus de dégâts attendus ; son équipe est tirée au hasard (5 Pokémon niveau 50) ou est une autre équipe du joueur.
  - Un Pokémon K.O. doit être remplacé ; le combat s'arrête quand une équipe n'a plus de Pokémon debout.
- **Non réalisé** : objets et effets secondaires des attaques (statut, altération des stats).

### Comptes de démonstration

Créés par `python manage.py seed` (mot de passe `Pokedex2026!` en développement, valeur de `SEED_MOT_DE_PASSE` sinon) :

| Pseudo | Rôle | Équipe |
|---|---|---|
| `chen` | Administrateur | — |
| `sacha` | Dresseur | Pikachu, Dracaufeu, Lokhlass, Ronflex, Florizarre |
| `ondine` | Dresseur | Staross, Léviator, Akwakwak, Aquali, Maraiste |

Le seed affiche aussi un code d'invitation libre pour tester l'inscription. `python manage.py seed --reset` recrée ces comptes.

## Tests

```bash
python manage.py test
```

Les tests couvrent les schémas PokéAPI, les pages, les comptes (bcrypt, codes d'invitation, limite de tentatives), les équipes (stats, limite de 5, EV) et le moteur de combat.

## Configuration (`.env`)

Copier `.env.example` en `.env` :

| Variable | Rôle |
|---|---|
| `MODE_DEV` | `true` : développement (debug, SQLite). `false` : production (MariaDB, HTTPS, cookies sécurisés). |
| `SECRET_KEY` | Clé secrète Django, obligatoire en production. |
| `ALLOWED_HOSTS` | Noms de domaine autorisés, séparés par des virgules. |
| `CSRF_TRUSTED_ORIGINS` | Origines HTTPS autorisées (ex. `https://mon-domaine.fr`). |
| `DEV_DB_NAME` | Fichier SQLite en développement. |
| `PROD_DB_HOST`, `PROD_DB_PORT`, `PROD_DB_NAME`, `PROD_DB_USER`, `PROD_DB_PASSWORD` | Accès à la base MariaDB de production. |
| `SEED_MOT_DE_PASSE` | Mot de passe des comptes de démonstration. |

Générer une clé secrète :

```bash
python -c "import secrets; print(secrets.token_urlsafe(50))"
```

## Déploiement

```
Internet ── HTTPS ──> Cloudflare ── tunnel ──> conteneur LXC (cloudflared → Gunicorn 127.0.0.1:8000)
                                                        │ réseau interne
                                                        ▼
                                                   MariaDB
```

- Le site tourne dans un conteneur LXC Debian, sans port ouvert : Cloudflare Tunnel l'expose en HTTPS.
- Le site et la base communiquent uniquement par le réseau interne ; l'utilisateur MariaDB n'est autorisé que depuis l'adresse du conteneur.
- À chaque démarrage, le service `whosdatpokemon` exécute `deploy/demarrage.sh` : récupération de la dernière version de `main`, installation des dépendances, migrations, seed, fichiers statiques, puis lancement de Gunicorn.

Mise en place :

1. Créer la base : adapter `IP_DU_CONTENEUR` et `MOT_DE_PASSE_BDD` dans `deploy/creer_bdd.sql`, puis l'exécuter sur MariaDB.
2. Dans le conteneur, en root : `bash deploy/installer_conteneur.sh` (installe Python, Git, cloudflared, crée l'utilisateur système, la clé de déploiement GitHub, le venv et le service).
3. Créer `/etc/whosdatpokemon/env` (variables ci-dessus, `MODE_DEV=false`) et relancer le script.
4. Cloudflare Tunnel : `cloudflared tunnel login`, `cloudflared tunnel create whosdatpokemon`, `cloudflared tunnel route dns whosdatpokemon <domaine>`, puis le service `cloudflared` vers `http://127.0.0.1:8000`.

Mettre à jour la production : pousser sur `main` puis `systemctl restart whosdatpokemon`.

## Auteurs

- MatheoCASSY
- Este98
