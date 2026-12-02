import random

from django.test import SimpleTestCase, TestCase
from django.urls import reverse

from comptes.models import Utilisateur
from equipes.models import Equipe, MembreEquipe
from pokedex.models import Pokemon

from .moteur import (
    Action,
    ActionInvalide,
    AttaqueEtat,
    CombattantEtat,
    EtatCombat,
    calculer_degats,
    choisir_attaque_ia,
    efficacite,
    jouer_tour,
)

TABLE = {'electric': {'water': 2.0, 'ground': 0.0}, 'water': {'fire': 2.0, 'water': 0.5}}


def attaque(nom: str, type_: str, puissance: int | None = 90, precision: int | None = 100, categorie: str = 'speciale') -> AttaqueEtat:
    return AttaqueEtat(id=1, nom=nom, type=type_, categorie=categorie, puissance=puissance, precision=precision)


def pokemon(nom: str, types: list[str], vitesse: int = 50, pv: int = 100, attaques: list[AttaqueEtat] | None = None) -> CombattantEtat:
    return CombattantEtat(
        nom=nom, pokemon_id=1, sprite_url='', niveau=50, types=types, pv_max=pv, pv=pv,
        attaque=70, defense=70, att_spe=70, def_spe=70, vitesse=vitesse,
        attaques=attaques or [attaque('Charge', 'normal', 40, categorie='physique')],
    )


class DegatsTests(SimpleTestCase):
    def test_efficacite_cumulee(self) -> None:
        self.assertEqual(efficacite(TABLE, 'electric', ['water']), 2.0)
        self.assertEqual(efficacite(TABLE, 'electric', ['water', 'ground']), 0.0)
        self.assertEqual(efficacite(TABLE, 'fire', ['grass']), 1.0)

    def test_stab_et_super_efficace(self) -> None:
        tonnerre = attaque('Tonnerre', 'electric')
        pika = pokemon('Pikachu', ['electric'])
        neutre = calculer_degats(pokemon('Rattata', ['normal']), pokemon('Cible', ['normal']), tonnerre, TABLE, random.Random(0))
        fort = calculer_degats(pika, pokemon('Carapuce', ['water']), tonnerre, TABLE, random.Random(0))
        self.assertGreater(fort.degats, neutre.degats * 2.5)
        self.assertEqual(fort.efficacite, 2.0)

    def test_aucun_effet(self) -> None:
        resultat = calculer_degats(pokemon('A', ['electric']), pokemon('B', ['ground']), attaque('Éclair', 'electric'), TABLE, random.Random(0))
        self.assertEqual(resultat.degats, 0)

    def test_precision(self) -> None:
        rate = calculer_degats(pokemon('A', ['normal']), pokemon('B', ['normal']), attaque('X', 'normal', precision=0), TABLE, random.Random(0))
        self.assertFalse(rate.touche)

    def test_ia_choisit_la_meilleure_attaque(self) -> None:
        ia = pokemon('IA', ['water'], attaques=[attaque('Charge', 'normal', 40), attaque('Surf', 'water', 90)])
        self.assertEqual(choisir_attaque_ia(ia, pokemon('Feu', ['fire']), TABLE).nom, 'Surf')


class TourTests(SimpleTestCase):
    def etat(self, vitesse_joueur: int, vitesse_ia: int) -> EtatCombat:
        return EtatCombat(
            nom_equipe_joueur='J', nom_equipe_adversaire='A',
            joueur=[pokemon('Rapide', ['normal'], vitesse_joueur), pokemon('Réserve', ['normal'])],
            adversaire=[pokemon('Adverse', ['normal'], vitesse_ia)],
        )

    def test_le_plus_rapide_attaque_en_premier(self) -> None:
        etat = self.etat(100, 10)
        jouer_tour(etat, Action(type='attaque', index=0), TABLE, random.Random(0))
        self.assertTrue(etat.journal[1].startswith('Rapide'))
        etat = self.etat(10, 100)
        jouer_tour(etat, Action(type='attaque', index=0), TABLE, random.Random(0))
        self.assertTrue(etat.journal[1].startswith('Adverse'))

    def test_changement_puis_attaque_adverse(self) -> None:
        etat = self.etat(100, 10)
        jouer_tour(etat, Action(type='changement', index=1), TABLE, random.Random(0))
        self.assertEqual(etat.pokemon_joueur.nom, 'Réserve')
        self.assertLess(etat.pokemon_joueur.pv, etat.pokemon_joueur.pv_max)

    def test_ko_remplacement_et_victoire(self) -> None:
        etat = self.etat(100, 10)
        etat.pokemon_joueur.pv = 1
        etat.pokemon_adversaire.vitesse = 200
        jouer_tour(etat, Action(type='attaque', index=0), TABLE, random.Random(0))
        self.assertTrue(etat.doit_remplacer)
        with self.assertRaises(ActionInvalide):
            jouer_tour(etat, Action(type='attaque', index=0), TABLE, random.Random(0))
        jouer_tour(etat, Action(type='changement', index=1), TABLE, random.Random(0))
        etat.pokemon_adversaire.pv = 1
        etat.pokemon_adversaire.vitesse = 1
        jouer_tour(etat, Action(type='attaque', index=0), TABLE, random.Random(0))
        self.assertEqual(etat.gagnant, 'joueur')

    def test_etat_serialisable(self) -> None:
        etat = self.etat(100, 10)
        self.assertEqual(EtatCombat.model_validate(etat.model_dump(mode='json')), etat)


class PagesCombatTests(TestCase):
    fixtures = ['pokedex']

    def test_combat_complet_contre_l_ia(self) -> None:
        dresseur = Utilisateur.objects.create_user('sacha', password='x')
        equipe = Equipe.objects.create(dresseur=dresseur, nom='Kanto')
        for pk in (6, 25, 94, 143, 150):
            MembreEquipe.creer(equipe, Pokemon.objects.get(pk=pk))
        self.client.force_login(dresseur)
        self.assertRedirects(self.client.post(reverse('combat:choix'), {'equipe': equipe.pk}), reverse('combat:tour'))
        for numero in range(400):
            etat = EtatCombat.model_validate(self.client.session['combat'])
            if etat.termine:
                break
            if etat.doit_remplacer:
                index = next(i for i, p in enumerate(etat.joueur) if not p.est_ko)
                self.client.post(reverse('combat:tour'), {'type': 'changement', 'index': index})
            else:
                index = numero % len(etat.pokemon_joueur.attaques)
                self.client.post(reverse('combat:tour'), {'type': 'attaque', 'index': index})
        self.assertTrue(EtatCombat.model_validate(self.client.session['combat']).termine)
        self.client.post(reverse('combat:quitter'))
        self.assertNotIn('combat', self.client.session)
