import random

from django.contrib.auth.decorators import login_required
from django.http import HttpRequest, HttpResponse
from django.shortcuts import redirect, render

from .forms import ChoixCombatForm
from .moteur import EtatCombat
from .preparation import combattants_equipe, equipe_aleatoire

CLE_SESSION = 'combat'


def lire_etat(request: HttpRequest) -> EtatCombat | None:
    donnees = request.session.get(CLE_SESSION)
    return EtatCombat.model_validate(donnees) if donnees else None


def enregistrer_etat(request: HttpRequest, etat: EtatCombat) -> None:
    request.session[CLE_SESSION] = etat.model_dump(mode='json')


@login_required
def choix(request: HttpRequest) -> HttpResponse:
    form = ChoixCombatForm(request.user, request.POST or None)
    if request.method == 'POST' and form.is_valid():
        equipe = form.cleaned_data['equipe']
        adverse = form.cleaned_data['adversaire']
        etat = EtatCombat(
            nom_equipe_joueur=equipe.nom,
            nom_equipe_adversaire=adverse.nom if adverse else 'Dresseur IA',
            joueur=combattants_equipe(equipe),
            adversaire=combattants_equipe(adverse) if adverse else equipe_aleatoire(random.Random()),
        )
        etat.journal.append(f'{etat.pokemon_joueur.nom}, go ! Ton adversaire envoie {etat.pokemon_adversaire.nom}.')
        enregistrer_etat(request, etat)
        return redirect('combat:tour')
    return render(request, 'combat/choix.html', {'form': form, 'combat_en_cours': lire_etat(request)})


@login_required
def tour(request: HttpRequest) -> HttpResponse:
    etat = lire_etat(request)
    if etat is None:
        return redirect('combat:choix')
    return render(request, 'combat/tour.html', {'etat': etat})
