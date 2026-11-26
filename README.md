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
