from collections.abc import Iterable
from concurrent.futures import ThreadPoolExecutor
from typing import TypeVar

import requests
from django.core.management.base import BaseCommand
from django.db import transaction
from pydantic import BaseModel

from pokedex.models import Type
from pokedex.schemas import TypeAPI, traduire

API = 'https://pokeapi.co/api/v2'
NB_TYPES = 18

S = TypeVar('S', bound=BaseModel)


class Command(BaseCommand):
    help = 'Importe les données des générations 1 à 3 depuis PokéAPI dans la base.'

    def add_arguments(self, parser) -> None:
        parser.add_argument('--threads', type=int, default=8, help='Requêtes simultanées vers PokéAPI.')

    def handle(self, *args, **options) -> None:
        self.session = requests.Session()
        self.threads: int = options['threads']
        self.importer_types()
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
