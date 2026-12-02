
import random

from django.test import SimpleTestCase, TestCase
from django.urls import reverse

from combat.forms import ChoixCombatForm
from combat.moteur import Action, ActionInvalide, EtatCombat, jouer_tour
from combat.preparation import ID_LUTTE, combattant
from comptes.models import Utilisateur
from equipes.models import Equipe, MembreEquipe
from pokedex.models import Pokemon

from .tests import TABLE, pokemon

PIKACHU, METAMORPH = 25, 132

def etat(joueur: list, adversaire: list) -> EtatCombat:
    return EtatCombat(nom_equipe_joueur='J', nom_equipe_adversaire='A', joueur=joueur, adversaire=adversaire)

class MoteurComplementsTests(SimpleTestCase):
    def test_defaite_puis_combat_termine(self) -> None:
        combat = etat([pokemon('Seul', ['normal'], vitesse=10, pv=1)], [pokemon('A', ['normal'], vitesse=100)])
        jouer_tour(combat, Action(type='attaque', index=0), TABLE, random.Random(0))
        self.assertEqual(combat.gagnant, 'adversaire')
        with self.assertRaises(ActionInvalide):
            jouer_tour(combat, Action(type='attaque', index=0), TABLE, random.Random(0))

    def test_egalite_de_vitesse_tiree_au_sort(self) -> None:
        premiers = set()
        for graine in range(30):
            combat = etat([pokemon('J', ['normal'], vitesse=50)], [pokemon('A', ['normal'], vitesse=50)])
            jouer_tour(combat, Action(type='attaque', index=0), TABLE, random.Random(graine))
            premiers.add(combat.journal[1].split()[0])
        self.assertEqual(premiers, {'J', 'Adverse'})


class VuesCombatTests(TestCase):
    fixtures = ['pokedex']

    def setUp(self) -> None:
        self.dresseur = Utilisateur.objects.create_user('sacha', password='x')
        self.equipe = Equipe.objects.create(dresseur=self.dresseur, nom='Kanto')
        MembreEquipe.creer(self.equipe, Pokemon.objects.get(pk=PIKACHU))
        self.client.force_login(self.dresseur)

    def test_lutte_si_aucune_attaque(self) -> None:
        membre = MembreEquipe.creer(self.equipe, Pokemon.objects.get(pk=METAMORPH))
        self.assertEqual([a.id for a in combattant(membre).attaques], [ID_LUTTE])

    def test_formulaire_ne_propose_que_ses_equipes_non_vides(self) -> None:
        Equipe.objects.create(dresseur=self.dresseur, nom='Vide')
        autre = Utilisateur.objects.create_user('pierre', password='x')
        equipe_autre = Equipe.objects.create(dresseur=autre, nom='Argenta')
        MembreEquipe.creer(equipe_autre, Pokemon.objects.get(pk=PIKACHU))
        self.assertEqual(list(ChoixCombatForm(self.dresseur).fields['equipe'].queryset), [self.equipe])
        self.client.post(reverse('combat:choix'), {'equipe': equipe_autre.pk})
        self.assertNotIn('combat', self.client.session)
