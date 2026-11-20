import random

from equipes.models import TAILLE_MAX_EQUIPE, Equipe, MembreEquipe, attaques_par_defaut
from pokedex.models import Attaque, Pokemon, Type

from .moteur import AttaqueEtat, CombattantEtat, TableEfficacite

NIVEAU_IA = 50
ID_LUTTE = 165


def charger_table() -> TableEfficacite:
    table: TableEfficacite = {}
    for attaquant in Type.objects.prefetch_related('double_vers', 'moitie_vers', 'aucun_vers'):
        ligne = table.setdefault(attaquant.code, {})
        ligne.update({t.code: 2.0 for t in attaquant.double_vers.all()})
        ligne.update({t.code: 0.5 for t in attaquant.moitie_vers.all()})
        ligne.update({t.code: 0.0 for t in attaquant.aucun_vers.all()})
    return table


def attaque_etat(attaque: Attaque) -> AttaqueEtat:
    return AttaqueEtat(
        id=attaque.id,
        nom=attaque.nom,
        type=attaque.type.code,
        categorie=attaque.categorie,
        puissance=attaque.puissance,
        precision=attaque.precision,
    )


def combattant(membre: MembreEquipe) -> CombattantEtat:
    stats = membre.stats()
    attaques = membre.attaques or attaques_par_defaut(membre.pokemon) or [Attaque.objects.select_related('type').get(pk=ID_LUTTE)]
    return CombattantEtat(
        nom=membre.nom,
        pokemon_id=membre.pokemon.id,
        sprite_url=membre.pokemon.sprite_url,
        niveau=membre.niveau,
        types=[t.code for t in membre.pokemon.types],
        pv_max=stats['pv'],
        pv=stats['pv'],
        attaque=stats['attaque'],
        defense=stats['defense'],
        att_spe=stats['att_spe'],
        def_spe=stats['def_spe'],
        vitesse=stats['vitesse'],
        attaques=[attaque_etat(a) for a in attaques],
    )


def combattants_equipe(equipe: Equipe) -> list[CombattantEtat]:
    membres = equipe.membres.select_related(
        'pokemon__type1', 'pokemon__type2',
        'attaque1__type', 'attaque2__type', 'attaque3__type', 'attaque4__type',
    )
    return [combattant(m) for m in membres]


def equipe_aleatoire(hasard: random.Random, taille: int = TAILLE_MAX_EQUIPE) -> list[CombattantEtat]:
    ids = hasard.sample(list(Pokemon.objects.values_list('id', flat=True)), taille)
    pokemons = Pokemon.objects.select_related('type1', 'type2').prefetch_related('attaques__type').filter(id__in=ids)
    return [combattant(MembreEquipe(pokemon=p, niveau=NIVEAU_IA)) for p in pokemons]
