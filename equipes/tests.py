from io import StringIO

from django.core.exceptions import ValidationError
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from comptes.models import Utilisateur
from pokedex.models import Pokemon

from .models import STATS, TAILLE_MAX_EQUIPE, Equipe, MembreEquipe, attaques_par_defaut, calculer_stat


class StatsTests(TestCase):
    def test_formule_generation_3(self) -> None:
        self.assertEqual(calculer_stat(35, 31, 0, 50, est_pv=True), 110)
        self.assertEqual(calculer_stat(90, 31, 252, 100), 279)
        self.assertEqual(calculer_stat(108, 24, 74, 78, est_pv=True), 289)


class EquipesTests(TestCase):
    fixtures = ['pokedex']

    def setUp(self) -> None:
        self.dresseur = Utilisateur.objects.create_user('sacha', password='x')
        self.equipe = Equipe.objects.create(dresseur=self.dresseur, nom='Kanto')
        self.client.force_login(self.dresseur)

    def test_attaques_par_defaut_offensives_et_distinctes(self) -> None:
        attaques = attaques_par_defaut(Pokemon.objects.get(pk=6))
        self.assertEqual(len(attaques), 4)
        self.assertEqual(len(set(attaques)), 4)
        self.assertTrue(all(a.est_offensive for a in attaques))

    def test_limite_de_cinq(self) -> None:
        for pk in range(1, TAILLE_MAX_EQUIPE + 1):
            MembreEquipe.creer(self.equipe, Pokemon.objects.get(pk=pk))
        with self.assertRaises(ValidationError):
            MembreEquipe.creer(self.equipe, Pokemon.objects.get(pk=25))
        self.assertEqual(self.equipe.membres.count(), TAILLE_MAX_EQUIPE)

    def test_ajout_depuis_la_fiche(self) -> None:
        reponse = self.client.post(reverse('equipes:ajouter_membre', args=[25]), {'equipe': self.equipe.pk})
        self.assertRedirects(reponse, reverse('equipes:detail', args=[self.equipe.pk]))
        self.assertEqual(self.equipe.membres.get().pokemon_id, 25)

    def test_somme_des_ev_limitee(self) -> None:
        membre = MembreEquipe.creer(self.equipe, Pokemon.objects.get(pk=25))
        donnees = {
            'surnom': '', 'niveau': 50, 'talent': membre.talent_id,
            'attaque1': membre.attaque1_id, 'attaque2': '', 'attaque3': '', 'attaque4': '',
            **{f'iv_{s}': 31 for s in STATS}, **{f'ev_{s}': 252 for s in STATS},
        }
        self.client.post(reverse('equipes:membre', args=[membre.pk]), donnees)
        membre.refresh_from_db()
        self.assertEqual(membre.total_ev, 0)
        donnees.update({f'ev_{s}': 0 for s in STATS}, ev_vitesse=252, ev_att_spe=252)
        self.client.post(reverse('equipes:membre', args=[membre.pk]), donnees)
        membre.refresh_from_db()
        self.assertEqual(membre.total_ev, 504)

    def test_equipe_d_un_autre_dresseur_inaccessible(self) -> None:
        autre = Utilisateur.objects.create_user('pierre', password='x')
        self.client.force_login(autre)
        self.assertEqual(self.client.get(reverse('equipes:detail', args=[self.equipe.pk])).status_code, 404)
        reponse = self.client.post(reverse('equipes:ajouter_membre', args=[25]), {'equipe': self.equipe.pk})
        self.assertEqual(reponse.status_code, 404)


class SeedTests(TestCase):
    def test_seed_idempotent(self) -> None:
        call_command('seed', stdout=StringIO())
        call_command('seed', stdout=StringIO())
        self.assertEqual(Pokemon.objects.count(), 386)
        self.assertEqual(Utilisateur.objects.count(), 3)
        self.assertEqual(MembreEquipe.objects.count(), 10)
        self.assertTrue(Utilisateur.objects.get(username='chen').est_admin)

    def test_seed_reset(self) -> None:
        call_command('seed', stdout=StringIO())
        Equipe.objects.filter(dresseur__username='sacha').delete()
        call_command('seed', '--reset', stdout=StringIO())
        self.assertEqual(Equipe.objects.filter(dresseur__username='sacha').count(), 1)
