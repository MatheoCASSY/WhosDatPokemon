from django.test import TestCase
from pydantic import ValidationError

from .models import Type
from .schemas import NamedRef, Nom, PokemonAPI, traduire


def ref(nom: str, ressource: str = 'type', identifiant: int = 1) -> dict:
    return {'name': nom, 'url': f'https://pokeapi.co/api/v2/{ressource}/{identifiant}/'}


def pokemon_json(**surcharges) -> dict:
    donnees = {
        'id': 25,
        'name': 'pikachu',
        'height': 4,
        'weight': 60,
        'types': [{'slot': 1, 'type': ref('electric', identifiant=13)}],
        'stats': [
            {'base_stat': v, 'stat': ref(n, 'stat')}
            for n, v in [('hp', 35), ('attack', 55), ('defense', 40),
                         ('special-attack', 50), ('special-defense', 50), ('speed', 90)]
        ],
        'abilities': [{'ability': ref('static', 'ability', 9), 'is_hidden': False}],
        'moves': [{'move': ref('thunderbolt', 'move', 85)}],
        'sprites': {'front_default': 'https://exemple/25.png'},
    }
    donnees.update(surcharges)
    return donnees


class SchemasAPITests(TestCase):
    def test_pokemon_valide(self) -> None:
        pokemon = PokemonAPI.model_validate(pokemon_json())
        self.assertEqual(pokemon.stat('speed'), 90)
        self.assertEqual(pokemon.types[0].type.id, 13)
        self.assertEqual(pokemon.sprites.meilleur, 'https://exemple/25.png')

    def test_rejette_un_json_incomplet(self) -> None:
        donnees = pokemon_json()
        del donnees['stats']
        with self.assertRaises(ValidationError):
            PokemonAPI.model_validate(donnees)

    def test_rejette_un_pokemon_sans_type(self) -> None:
        with self.assertRaises(ValidationError):
            PokemonAPI.model_validate(pokemon_json(types=[]))

    def test_id_depuis_url(self) -> None:
        self.assertEqual(NamedRef.model_validate(ref('fire', identifiant=10)).id, 10)

    def test_traduction_avec_repli(self) -> None:
        noms = [Nom.model_validate({'name': 'Feu', 'language': ref('fr', 'language', 5)})]
        self.assertEqual(traduire(noms, 'fire'), 'Feu')
        self.assertEqual(traduire(noms, 'fire', langue='de'), 'fire')


class EfficaciteTests(TestCase):
    def setUp(self) -> None:
        self.feu = Type.objects.create(id=10, code='fire', nom='Feu')
        self.eau = Type.objects.create(id=11, code='water', nom='Eau')
        self.plante = Type.objects.create(id=12, code='grass', nom='Plante')
        self.feu.double_vers.add(self.plante)
        self.feu.moitie_vers.add(self.eau)

    def test_efficacite(self) -> None:
        self.assertEqual(self.feu.efficacite_contre(self.plante), 2.0)
        self.assertEqual(self.feu.efficacite_contre(self.eau), 0.5)
        self.assertEqual(self.eau.efficacite_contre(self.feu), 1.0)
