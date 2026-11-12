from django.db.models import Q, QuerySet
from django.http import HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, render

from .models import Attaque, Pokemon, Talent, Type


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


def detail(request: HttpRequest, pk: int) -> HttpResponse:
    pokemon = get_object_or_404(
        Pokemon.objects.select_related('type1', 'type2').prefetch_related('talents', 'attaques__type'),
        pk=pk,
    )
    stats = [
        ('PV', pokemon.pv), ('Attaque', pokemon.attaque), ('Défense', pokemon.defense),
        ('Att. Spé.', pokemon.att_spe), ('Déf. Spé.', pokemon.def_spe), ('Vitesse', pokemon.vitesse),
    ]
    return render(request, 'pokedex/detail.html', {
        'pokemon': pokemon,
        'stats': stats,
        'attaques': sorted(pokemon.attaques.all(), key=lambda a: (a.type_id, a.nom)),
        'precedent': Pokemon.objects.filter(pk__lt=pokemon.pk).order_by('-pk').first(),
        'suivant': Pokemon.objects.filter(pk__gt=pokemon.pk).order_by('pk').first(),
    })


def liste_types(request: HttpRequest) -> HttpResponse:
    types = list(Type.objects.prefetch_related('double_vers', 'moitie_vers', 'aucun_vers'))
    tableau = []
    for attaquant in types:
        doubles = {t.pk for t in attaquant.double_vers.all()}
        moities = {t.pk for t in attaquant.moitie_vers.all()}
        aucuns = {t.pk for t in attaquant.aucun_vers.all()}
        ligne = []
        for defenseur in types:
            if defenseur.pk in aucuns:
                ligne.append('0')
            elif defenseur.pk in doubles:
                ligne.append('2')
            elif defenseur.pk in moities:
                ligne.append('½')
            else:
                ligne.append('')
        tableau.append((attaquant, ligne))
    return render(request, 'pokedex/types.html', {'types': types, 'tableau': tableau})


def liste_attaques(request: HttpRequest) -> HttpResponse:
    recherche = request.GET.get('q', '').strip()
    code_type = request.GET.get('type', '')
    categorie = request.GET.get('categorie', '')
    attaques = Attaque.objects.select_related('type')
    if recherche:
        attaques = attaques.filter(nom__icontains=recherche)
    if code_type:
        attaques = attaques.filter(type__code=code_type)
    if categorie:
        attaques = attaques.filter(categorie=categorie)
    return render(request, 'pokedex/attaques.html', {
        'attaques': attaques,
        'types': Type.objects.all(),
        'categories': Attaque.Categorie.choices,
        'recherche': recherche,
        'code_type': code_type,
        'categorie': categorie,
    })


def liste_talents(request: HttpRequest) -> HttpResponse:
    recherche = request.GET.get('q', '').strip()
    talents = Talent.objects.prefetch_related('pokemons')
    if recherche:
        talents = talents.filter(Q(nom__icontains=recherche) | Q(description__icontains=recherche))
    return render(request, 'pokedex/talents.html', {'talents': talents, 'recherche': recherche})
