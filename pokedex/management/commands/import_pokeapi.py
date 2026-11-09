from collections.abc import Iterable
from concurrent.futures import ThreadPoolExecutor
from typing import TypeVar

import requests
from django.core.management.base import BaseCommand
from django.db import transaction
from pydantic import BaseModel

from pokedex.models import Attaque, Pokemon, Talent, Type
from pokedex.schemas import AttaqueAPI, EspeceAPI, PokemonAPI, TalentAPI, TypeAPI, traduire

API = 'https://pokeapi.co/api/v2'
NB_TYPES = 18
NB_TALENTS = 76
NB_ATTAQUES = 354
NB_POKEMONS = 386

CATEGORIES = {
    'physical': Attaque.Categorie.PHYSIQUE,
    'special': Attaque.Categorie.SPECIALE,
    'status': Attaque.Categorie.STATUT,
}

S = TypeVar('S', bound=BaseModel)


class Command(BaseCommand):
    help = 'Importe les données des générations 1 à 3 depuis PokéAPI dans la base.'

    def add_arguments(self, parser) -> None:
        parser.add_argument('--threads', type=int, default=8, help='Requêtes simultanées vers PokéAPI.')
        parser.add_argument('--pokemons', type=int, default=NB_POKEMONS, help='Nombre de Pokémon à importer.')

    def handle(self, *args, **options) -> None:
        self.session = requests.Session()
        self.threads: int = options['threads']
        self.importer_types()
        self.importer_talents()
        self.importer_attaques()
        self.importer_pokemons(options['pokemons'])
        self.stdout.write(self.style.SUCCESS('Import terminé.'))

    def recuperer(self, ressource: str, ids: Iterable[int], schema: type[S]) -> list[S]:
        def charger(identifiant: int) -> S:
            reponse = self.session.get(f'{API}/{ressource}/{identifiant}/', timeout=30)
            reponse.raise_for_status()
            return schema.model_validate(reponse.json())

        ids = list(ids)
        self.stdout.write(f'Téléchargement de {len(ids)} {ressource}...')
        with ThreadPoolExecutor(max_workers=self.threads) as pool:
            return list(pool.map(charger, ids))

    @transaction.atomic
    def importer_types(self) -> None:
        donnees = self.recuperer('type', range(1, NB_TYPES + 1), TypeAPI)
        types = {
            d.name: Type.objects.update_or_create(id=d.id, defaults={'code': d.name, 'nom': traduire(d.names, d.name)})[0]
            for d in donnees
        }

        def cibles(refs) -> list[Type]:
            return [types[r.name] for r in refs if r.name in types]

        for d in donnees:
            t = types[d.name]
            t.double_vers.set(cibles(d.damage_relations.double_damage_to))
            t.moitie_vers.set(cibles(d.damage_relations.half_damage_to))
            t.aucun_vers.set(cibles(d.damage_relations.no_damage_to))
        self.stdout.write(f'{len(types)} types importés.')

    @transaction.atomic
    def importer_talents(self) -> None:
        donnees = self.recuperer('ability', range(1, NB_TALENTS + 1), TalentAPI)
        for d in donnees:
            Talent.objects.update_or_create(
                id=d.id, defaults={'nom': traduire(d.names, d.name), 'description': d.description()}
            )
        self.stdout.write(f'{len(donnees)} talents importés.')

    @transaction.atomic
    def importer_attaques(self) -> None:
        donnees = self.recuperer('move', range(1, NB_ATTAQUES + 1), AttaqueAPI)
        types = {t.code: t for t in Type.objects.all()}
        for d in donnees:
            Attaque.objects.update_or_create(
                id=d.id,
                defaults={
                    'nom': traduire(d.names, d.name),
                    'type': types[d.type.name],
                    'categorie': CATEGORIES[d.damage_class.name],
                    'puissance': d.power,
                    'precision': d.accuracy,
                    'pp': d.pp or 0,
                },
            )
        self.stdout.write(f'{len(donnees)} attaques importées.')

    @transaction.atomic
    def importer_pokemons(self, nombre: int) -> None:
        ids = range(1, min(nombre, NB_POKEMONS) + 1)
        pokemons = self.recuperer('pokemon', ids, PokemonAPI)
        especes = {e.id: e for e in self.recuperer('pokemon-species', ids, EspeceAPI)}
        types = {t.code: t for t in Type.objects.all()}
        talents = set(Talent.objects.values_list('id', flat=True))
        attaques = set(Attaque.objects.values_list('id', flat=True))

        for d in pokemons:
            emplacements = sorted(d.types, key=lambda e: e.slot)
            pokemon, _ = Pokemon.objects.update_or_create(
                id=d.id,
                defaults={
                    'nom': traduire(especes[d.id].names, d.name.capitalize()),
                    'sprite_url': d.sprites.meilleur,
                    'taille': d.height,
                    'poids': d.weight,
                    'type1': types[emplacements[0].type.name],
                    'type2': types[emplacements[1].type.name] if len(emplacements) > 1 else None,
                    'pv': d.stat('hp'),
                    'attaque': d.stat('attack'),
                    'defense': d.stat('defense'),
                    'att_spe': d.stat('special-attack'),
                    'def_spe': d.stat('special-defense'),
                    'vitesse': d.stat('speed'),
                },
            )
            pokemon.talents.set([a.ability.id for a in d.abilities if a.ability.id in talents])
            pokemon.attaques.set({m.move.id for m in d.moves if m.move.id in attaques})
        self.stdout.write(f'{len(pokemons)} Pokémon importés.')
