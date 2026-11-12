from django.test import TestCase
from django.urls import reverse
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


class PagesPokedexTests(TestCase):
    fixtures = ['pokedex']

    def test_index_affiche_les_386(self) -> None:
        reponse = self.client.get(reverse('pokedex:index'))
        self.assertEqual(reponse.status_code, 200)
        self.assertEqual(len(reponse.context['pokemons']), 386)

    def test_recherche_par_nom_et_numero(self) -> None:
        par_nom = self.client.get(reverse('pokedex:index'), {'q': 'pika'}).context['pokemons']
        par_numero = self.client.get(reverse('pokedex:index'), {'q': '#25'}).context['pokemons']
        self.assertEqual([p.id for p in par_nom], [25])
        self.assertEqual([p.id for p in par_numero], [25])

    def test_filtre_par_type(self) -> None:
        pokemons = self.client.get(reverse('pokedex:index'), {'type': 'dragon'}).context['pokemons']
        self.assertTrue(pokemons)
        self.assertTrue(all('dragon' in {t.code for t in p.types} for p in pokemons))

    def test_fiche_et_navigation(self) -> None:
        reponse = self.client.get(reverse('pokedex:detail', args=[25]))
        self.assertEqual(reponse.context['precedent'].id, 24)
        self.assertEqual(reponse.context['suivant'].id, 26)
        self.assertIsNone(self.client.get(reverse('pokedex:detail', args=[1])).context['precedent'])
        self.assertIsNone(self.client.get(reverse('pokedex:detail', args=[386])).context['suivant'])

    def test_fiche_inconnue(self) -> None:
        self.assertEqual(self.client.get(reverse('pokedex:detail', args=[999])).status_code, 404)


class PagesIndexTests(TestCase):
    fixtures = ['pokedex']

    def test_page_types(self) -> None:
        reponse = self.client.get(reverse('pokedex:types'))
        self.assertEqual(reponse.status_code, 200)
        self.assertEqual(len(reponse.context['tableau']), 18)

    def test_page_attaques_filtrees(self) -> None:
        reponse = self.client.get(reverse('pokedex:attaques'), {'type': 'fire', 'categorie': 'speciale'})
        attaques = reponse.context['attaques']
        self.assertTrue(attaques)
        self.assertTrue(all(a.type.code == 'fire' and a.categorie == 'speciale' for a in attaques))

    def test_page_talents(self) -> None:
        reponse = self.client.get(reverse('pokedex:talents'), {'q': 'Statik'})
        self.assertEqual([t.nom for t in reponse.context['talents']], ['Statik'])

    def test_liens_du_menu(self) -> None:
        contenu = self.client.get(reverse('pokedex:index')).content.decode()
        for nom in ('types', 'attaques', 'talents'):
            self.assertIn(f'href="{reverse(f"pokedex:{nom}")}"', contenu)
