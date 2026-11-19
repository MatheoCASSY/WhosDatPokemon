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


class Action(BaseModel):
    type: Literal['attaque', 'changement']
    index: int = Field(ge=0)


class ActionInvalide(ValueError):
    pass


def message_efficacite(multiplicateur: float) -> str:
    if multiplicateur == 0:
        return " Ça n'a aucun effet."
    if multiplicateur > 1:
        return " C'est super efficace !"
    if multiplicateur < 1:
        return " Ce n'est pas très efficace."
    return ''


def attaquer(etat: EtatCombat, camp: Camp, attaque: AttaqueEtat, table: TableEfficacite, hasard: random.Random) -> None:
    attaquant, defenseur = (
        (etat.pokemon_joueur, etat.pokemon_adversaire) if camp == 'joueur'
        else (etat.pokemon_adversaire, etat.pokemon_joueur)
    )
    prefixe = '' if camp == 'joueur' else 'Adverse : '
    resultat = calculer_degats(attaquant, defenseur, attaque, table, hasard)
    if not resultat.touche:
        etat.journal.append(f'{prefixe}{attaquant.nom} utilise {attaque.nom}… mais rate son attaque !')
        return
    if attaque.categorie == 'statut' or not attaque.puissance:
        etat.journal.append(f'{prefixe}{attaquant.nom} utilise {attaque.nom}… mais rien ne se passe.')
        return
    defenseur.pv = max(0, defenseur.pv - resultat.degats)
    etat.journal.append(
        f'{prefixe}{attaquant.nom} utilise {attaque.nom} : {resultat.degats} dégâts.'
        f'{message_efficacite(resultat.efficacite)}'
    )
    if defenseur.est_ko:
        etat.journal.append(f'{defenseur.nom} est K.O. !')


def premier_debout(equipe: list[CombattantEtat]) -> int | None:
    return next((i for i, c in enumerate(equipe) if not c.est_ko), None)


def changer(etat: EtatCombat, index: int) -> None:
    if index >= len(etat.joueur) or etat.joueur[index].est_ko or index == etat.actif_joueur:
        raise ActionInvalide('Ce Pokémon ne peut pas entrer en combat.')
    etat.actif_joueur = index
    etat.journal.append(f'{etat.pokemon_joueur.nom}, à toi !')


def apres_ko(etat: EtatCombat) -> None:
    if etat.pokemon_adversaire.est_ko:
        suivant = premier_debout(etat.adversaire)
        if suivant is None:
            etat.gagnant = 'joueur'
            etat.journal.append("L'équipe adverse est battue. Victoire !")
            return
        etat.actif_adversaire = suivant
        etat.journal.append(f"L'adversaire envoie {etat.pokemon_adversaire.nom}.")
    if etat.pokemon_joueur.est_ko:
        if premier_debout(etat.joueur) is None:
            etat.gagnant = 'adversaire'
            etat.journal.append('Tous tes Pokémon sont K.O. Défaite…')
            return
        etat.doit_remplacer = True


def jouer_tour(etat: EtatCombat, action: Action, table: TableEfficacite, hasard: random.Random) -> None:
    if etat.termine:
        raise ActionInvalide('Le combat est terminé.')
    if etat.doit_remplacer:
        if action.type != 'changement':
            raise ActionInvalide('Choisis un Pokémon pour remplacer celui qui est K.O.')
        changer(etat, action.index)
        etat.doit_remplacer = False
        return

    etat.journal.append(f'— Tour {etat.tour} —')
    attaque_ia = choisir_attaque_ia(etat.pokemon_adversaire, etat.pokemon_joueur, table)
    if action.type == 'changement':
        changer(etat, action.index)
        attaquer(etat, 'adversaire', attaque_ia, table, hasard)
    else:
        if action.index >= len(etat.pokemon_joueur.attaques):
            raise ActionInvalide('Attaque inconnue.')
        attaque_joueur = etat.pokemon_joueur.attaques[action.index]
        joueur_d_abord = (
            etat.pokemon_joueur.vitesse > etat.pokemon_adversaire.vitesse
            or (etat.pokemon_joueur.vitesse == etat.pokemon_adversaire.vitesse and hasard.random() < 0.5)
        )
        ordre: list[tuple[Camp, AttaqueEtat]] = [('joueur', attaque_joueur), ('adversaire', attaque_ia)]
        if not joueur_d_abord:
            ordre.reverse()
        for camp, attaque in ordre:
            attaquer(etat, camp, attaque, table, hasard)
            if etat.pokemon_joueur.est_ko or etat.pokemon_adversaire.est_ko:
                break
    apres_ko(etat)
    etat.tour += 1
