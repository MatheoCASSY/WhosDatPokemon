import os

from django.core.management import call_command
from django.core.management.base import BaseCommand
from django.db import transaction

from comptes.models import CodeInvitation, Utilisateur
from equipes.models import Equipe, MembreEquipe
from pokedex.models import Pokemon

MOT_DE_PASSE_DEMO = 'Pokedex2026!'

COMPTES = {
    'chen': {'admin': True, 'equipes': {}},
    'sacha': {'admin': False, 'equipes': {'Équipe de Sacha': [25, 6, 131, 143, 3]}},
    'ondine': {'admin': False, 'equipes': {"Équipe d'Ondine": [121, 130, 55, 134, 195]}},
}


class Command(BaseCommand):
    help = 'Remplit la base : pokédex depuis la fixture, comptes et équipes de démonstration.'

    def add_arguments(self, parser) -> None:
        parser.add_argument('--reset', action='store_true', help='Supprime puis recrée les comptes de démonstration.')

    def handle(self, *args, **options) -> None:
        if options['reset']:
            supprimes, _ = Utilisateur.objects.filter(username__in=COMPTES).delete()
            self.stdout.write(f'Données de démonstration supprimées ({supprimes} objets).')
        if Pokemon.objects.exists():
            self.stdout.write('Pokédex déjà présent.')
        else:
            call_command('loaddata', 'pokedex', verbosity=0)
            self.stdout.write(f'Pokédex chargé : {Pokemon.objects.count()} Pokémon.')
        self.creer_comptes(os.environ.get('SEED_MOT_DE_PASSE') or MOT_DE_PASSE_DEMO)
        self.stdout.write(self.style.SUCCESS('Seed terminé.'))

    @transaction.atomic
    def creer_comptes(self, mot_de_passe: str) -> None:
        for nom, config in COMPTES.items():
            utilisateur, cree = Utilisateur.objects.get_or_create(username=nom)
            if cree:
                utilisateur.set_password(mot_de_passe)
                utilisateur.is_staff = utilisateur.is_superuser = config['admin']
                utilisateur.save()
                self.stdout.write(f'Compte créé : {nom} ({utilisateur.get_role_display()}).')
            for nom_equipe, ids in config['equipes'].items():
                equipe, cree = Equipe.objects.get_or_create(dresseur=utilisateur, nom=nom_equipe)
                if cree:
                    for pokemon in Pokemon.objects.filter(id__in=ids):
                        MembreEquipe.creer(equipe, pokemon)
                    self.stdout.write(f'Équipe créée : {nom_equipe}.')
        admin = Utilisateur.objects.get(username='chen')
        code = CodeInvitation.objects.filter(utilise_le__isnull=True).first() or CodeInvitation.objects.create(cree_par=admin)
        self.stdout.write(f"Code d'invitation disponible : {code.code}")
