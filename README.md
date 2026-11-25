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
