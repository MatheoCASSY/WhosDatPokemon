# WhosDatPokemon

Pokédex web (générations 1 à 3, 386 Pokémon) avec comptes, équipes de 5 et combat contre une IA.
Projet EPSI B3 Python, binôme MatheoCASSY / Este98.

## Stack

- Python 3.12+, Django 6.1 (templates serveur, ORM, auth, sessions)
- SQLite en développement, MariaDB en production (PyMySQL), choix par `MODE_DEV` dans `.env`
- Pydantic v2 : validation typée des données PokéAPI et de l'état de combat
- bcrypt : hachage des mots de passe
- requests : import depuis PokéAPI (uniquement dans la commande d'import)
- Bootstrap 5.3 (CDN) + `static/css/style.css`
- Production : Gunicorn + WhiteNoise, service systemd, Cloudflare Tunnel

Apps Django :

| App | Rôle |
|---|---|
| `pokedex` | Types, talents, attaques, Pokémon ; import PokéAPI ; pages pokédex |
| `comptes` | Utilisateur avec rôle (admin / dresseur), codes d'invitation, inscription, connexion |
| `equipes` | Équipes de 5, IV / EV, stats ; commande `seed` |
| `combat` | Moteur de combat (`moteur.py`), préparation des équipes, pages de combat |

## Commandes

```bash
python -m venv .venv
source .venv/bin/activate            # Windows : .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
python manage.py migrate
python manage.py seed                # pokédex + comptes de démo (seed --reset pour les recréer)
python manage.py runserver           # http://127.0.0.1:8000
```

Avec Docker : `docker compose up --build`.

Réimporter les données depuis PokéAPI : `python manage.py import_pokeapi`, puis `python manage.py dumpdata pokedex --indent 1 -o pokedex/fixtures/pokedex.json`.

Tests et vérifications (à lancer avant chaque commit) :

```bash
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test                # tous les tests
python manage.py test combat         # une seule app
```

## Git

### Branches

- `main` est protégée : jamais de commit direct.
- Une branche par fonctionnalité, créée depuis `main` à jour : `feature/<nom-court>` (ex. `feature/combat`), `fix/<nom-court>` pour un correctif.

```bash
git switch main && git pull
git switch -c feature/<nom-court>
```

### Commits

- En français, format Conventional Commits : `type: description` à l'infinitif présent, en minuscules, sans point final.
- Types : `feat`, `fix`, `test`, `docs`, `style`, `refactor`, `chore`.
- Un sujet par commit ; le projet doit fonctionner après chaque commit (`check` et tests OK).

Exemples : `feat: ajoute la recherche par nom`, `fix: corrige le calcul des PV au niveau 100`.
