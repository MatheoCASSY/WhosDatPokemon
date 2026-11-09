from django.http import HttpRequest, HttpResponse
from django.shortcuts import render

from .models import Pokemon


def index(request: HttpRequest) -> HttpResponse:
    pokemons = Pokemon.objects.select_related('type1', 'type2')
    return render(request, 'pokedex/index.html', {'pokemons': pokemons})
