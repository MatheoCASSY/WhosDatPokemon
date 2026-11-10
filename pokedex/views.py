from django.db.models import Q, QuerySet
from django.http import HttpRequest, HttpResponse
from django.shortcuts import render

from .models import Pokemon, Type


def filtrer_pokemons(recherche: str, code_type: str) -> QuerySet[Pokemon]:
    pokemons = Pokemon.objects.select_related('type1', 'type2')
    if recherche:
        critere = Q(nom__icontains=recherche)
        if recherche.lstrip('#').isdigit():
            critere |= Q(id=int(recherche.lstrip('#')))
        pokemons = pokemons.filter(critere)
    if code_type:
        pokemons = pokemons.filter(Q(type1__code=code_type) | Q(type2__code=code_type))
    return pokemons


def index(request: HttpRequest) -> HttpResponse:
    recherche = request.GET.get('q', '').strip()
    code_type = request.GET.get('type', '')
    return render(request, 'pokedex/index.html', {
        'pokemons': filtrer_pokemons(recherche, code_type),
        'types': Type.objects.all(),
        'recherche': recherche,
        'code_type': code_type,
    })
