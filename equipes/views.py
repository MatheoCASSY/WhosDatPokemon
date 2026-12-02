from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.http import HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from pokedex.models import Pokemon

from .forms import LIBELLES_STATS, EquipeForm, MembreForm
from .models import TAILLE_MAX_EQUIPE, TOTAL_EV_MAX, Equipe, MembreEquipe


@login_required
def liste_equipes(request: HttpRequest) -> HttpResponse:
    form = EquipeForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        equipe = form.save(commit=False)
        equipe.dresseur = request.user
        equipe.save()
        messages.success(request, f'Équipe « {equipe.nom} » créée.')
        return redirect('equipes:liste')
    equipes = request.user.equipes.prefetch_related('membres__pokemon')
    return render(request, 'equipes/liste.html', {'equipes': equipes, 'form': form})


def equipe_du_dresseur(request: HttpRequest, pk: int) -> Equipe:
    return get_object_or_404(Equipe, pk=pk, dresseur=request.user)


@login_required
def detail_equipe(request: HttpRequest, pk: int) -> HttpResponse:
    equipe = equipe_du_dresseur(request, pk)
    form = EquipeForm(request.POST or None, instance=equipe)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Équipe renommée.')
        return redirect('equipes:detail', pk=equipe.pk)
    membres = equipe.membres.select_related(
        'pokemon__type1', 'pokemon__type2', 'talent',
        'attaque1__type', 'attaque2__type', 'attaque3__type', 'attaque4__type',
    )
    return render(request, 'equipes/detail.html', {
        'equipe': equipe, 'membres': membres, 'form': form, 'taille_max': TAILLE_MAX_EQUIPE,
    })


@login_required
@require_POST
def supprimer_equipe(request: HttpRequest, pk: int) -> HttpResponse:
    equipe = equipe_du_dresseur(request, pk)
    equipe.delete()
    messages.success(request, f'Équipe « {equipe.nom} » supprimée.')
    return redirect('equipes:liste')


@login_required
@require_POST
def retirer_membre(request: HttpRequest, pk: int) -> HttpResponse:
    membre = get_object_or_404(MembreEquipe, pk=pk, equipe__dresseur=request.user)
    membre.delete()
    messages.success(request, f'{membre.nom} a quitté l\'équipe.')
    return redirect('equipes:detail', pk=membre.equipe_id)


@login_required
@require_POST
def ajouter_membre(request: HttpRequest, pokemon_pk: int) -> HttpResponse:
    pokemon = get_object_or_404(Pokemon, pk=pokemon_pk)
    equipe = equipe_du_dresseur(request, request.POST.get('equipe', 0))
    try:
        MembreEquipe.creer(equipe, pokemon)
    except ValidationError as erreur:
        messages.error(request, ' '.join(erreur.messages))
        return redirect('pokedex:detail', pk=pokemon.pk)
    messages.success(request, f'{pokemon.nom} a rejoint « {equipe.nom} ».')
    return redirect('equipes:detail', pk=equipe.pk)


@login_required
def detail_membre(request: HttpRequest, pk: int) -> HttpResponse:
    membre = get_object_or_404(
        MembreEquipe.objects.select_related('equipe', 'pokemon__type1', 'pokemon__type2'),
        pk=pk,
        equipe__dresseur=request.user,
    )
    form = MembreForm(request.POST or None, instance=membre)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, f'{membre.nom} a été mis à jour.')
        return redirect('equipes:membre', pk=membre.pk)
    stats = list(zip(LIBELLES_STATS, membre.stats().values(), strict=True))
    return render(request, 'equipes/membre.html', {
        'membre': membre, 'form': form, 'stats': stats, 'total_ev_max': TOTAL_EV_MAX,
    })
