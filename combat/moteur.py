import random
from dataclasses import dataclass
from typing import Literal

from pydantic import BaseModel, Field

Camp = Literal['joueur', 'adversaire']
TableEfficacite = dict[str, dict[str, float]]

STAB = 1.5


class AttaqueEtat(BaseModel):
    id: int
    nom: str
    type: str
    categorie: Literal['physique', 'speciale', 'statut']
    puissance: int | None = None
    precision: int | None = None


class CombattantEtat(BaseModel):
    nom: str
    pokemon_id: int
    sprite_url: str
    niveau: int = Field(ge=1, le=100)
    types: list[str] = Field(min_length=1, max_length=2)
    pv_max: int = Field(gt=0)
    pv: int = Field(ge=0)
    attaque: int
    defense: int
    att_spe: int
    def_spe: int
    vitesse: int
    attaques: list[AttaqueEtat] = Field(min_length=1, max_length=4)

    @property
    def est_ko(self) -> bool:
        return self.pv <= 0

    @property
    def pourcentage_pv(self) -> int:
        return round(100 * self.pv / self.pv_max)


class EtatCombat(BaseModel):
    nom_equipe_joueur: str
    nom_equipe_adversaire: str
    joueur: list[CombattantEtat] = Field(min_length=1)
    adversaire: list[CombattantEtat] = Field(min_length=1)
    actif_joueur: int = 0
    actif_adversaire: int = 0
    tour: int = 1
    journal: list[str] = []
    doit_remplacer: bool = False
    gagnant: Camp | None = None

    @property
    def pokemon_joueur(self) -> CombattantEtat:
        return self.joueur[self.actif_joueur]

    @property
    def pokemon_adversaire(self) -> CombattantEtat:
        return self.adversaire[self.actif_adversaire]

    @property
    def termine(self) -> bool:
        return self.gagnant is not None


@dataclass
class ResultatAttaque:
    degats: int
    efficacite: float
    touche: bool


def efficacite(table: TableEfficacite, type_attaque: str, types_cible: list[str]) -> float:
    multiplicateur = 1.0
    for type_cible in types_cible:
        multiplicateur *= table.get(type_attaque, {}).get(type_cible, 1.0)
    return multiplicateur


def calculer_degats(
    attaquant: CombattantEtat,
    defenseur: CombattantEtat,
    attaque: AttaqueEtat,
    table: TableEfficacite,
    hasard: random.Random,
) -> ResultatAttaque:
    if attaque.precision is not None and hasard.randint(1, 100) > attaque.precision:
        return ResultatAttaque(degats=0, efficacite=1.0, touche=False)
    if attaque.categorie == 'statut' or not attaque.puissance:
        return ResultatAttaque(degats=0, efficacite=1.0, touche=True)
    if attaque.categorie == 'physique':
        force, resistance = attaquant.attaque, defenseur.defense
    else:
        force, resistance = attaquant.att_spe, defenseur.def_spe
    multiplicateur = efficacite(table, attaque.type, defenseur.types)
    if multiplicateur == 0:
        return ResultatAttaque(degats=0, efficacite=0.0, touche=True)
    base = ((2 * attaquant.niveau / 5 + 2) * attaque.puissance * force / resistance) / 50 + 2
    stab = STAB if attaque.type in attaquant.types else 1.0
    aleatoire = hasard.randint(85, 100) / 100
    return ResultatAttaque(degats=max(1, int(base * stab * multiplicateur * aleatoire)), efficacite=multiplicateur, touche=True)


def choisir_attaque_ia(attaquant: CombattantEtat, defenseur: CombattantEtat, table: TableEfficacite) -> AttaqueEtat:
    def esperance(attaque: AttaqueEtat) -> float:
        if attaque.categorie == 'statut' or not attaque.puissance:
            return 0.0
        if attaque.categorie == 'physique':
            ratio = attaquant.attaque / defenseur.defense
        else:
            ratio = attaquant.att_spe / defenseur.def_spe
        stab = STAB if attaque.type in attaquant.types else 1.0
        precision = (attaque.precision or 100) / 100
        return attaque.puissance * ratio * stab * precision * efficacite(table, attaque.type, defenseur.types)

    return max(attaquant.attaques, key=esperance)
