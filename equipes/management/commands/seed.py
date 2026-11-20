from django.core.management import call_command
from django.core.management.base import BaseCommand

from pokedex.models import Pokemon


class Command(BaseCommand):
    help = 'Remplit la base : pokédex depuis la fixture.'

    def handle(self, *args, **options) -> None:
        if Pokemon.objects.exists():
            self.stdout.write('Pokédex déjà présent.')
        else:
            call_command('loaddata', 'pokedex', verbosity=0)
            self.stdout.write(f'Pokédex chargé : {Pokemon.objects.count()} Pokémon.')
        self.stdout.write(self.style.SUCCESS('Seed terminé.'))
