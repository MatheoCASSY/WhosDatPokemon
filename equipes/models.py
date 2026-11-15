from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

from pokedex.models import Attaque, Pokemon, Talent

TAILLE_MAX_EQUIPE = 5
TOTAL_EV_MAX = 510
STATS = ('pv', 'attaque', 'defense', 'att_spe', 'def_spe', 'vitesse')


def calculer_stat(base: int, iv: int, ev: int, niveau: int, est_pv: bool = False) -> int:
    valeur = (2 * base + iv + ev // 4) * niveau // 100
    return valeur + niveau + 10 if est_pv else valeur + 5


def champ_iv() -> models.PositiveSmallIntegerField:
    return models.PositiveSmallIntegerField(default=31, validators=[MaxValueValidator(31)])


def champ_ev() -> models.PositiveSmallIntegerField:
    return models.PositiveSmallIntegerField(default=0, validators=[MaxValueValidator(252)])


class Equipe(models.Model):
    dresseur = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='equipes')
    nom = models.CharField(max_length=40)
    creee_le = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['creee_le']

    def __str__(self) -> str:
        return self.nom

    @property
    def est_complete(self) -> bool:
        return self.membres.count() >= TAILLE_MAX_EQUIPE


class MembreEquipe(models.Model):
    equipe = models.ForeignKey(Equipe, on_delete=models.CASCADE, related_name='membres')
    pokemon = models.ForeignKey(Pokemon, on_delete=models.PROTECT, related_name='+')
    surnom = models.CharField(max_length=20, blank=True)
    niveau = models.PositiveSmallIntegerField(default=50, validators=[MinValueValidator(1), MaxValueValidator(100)])
    talent = models.ForeignKey(Talent, on_delete=models.SET_NULL, null=True, blank=True, related_name='+')
    attaque1 = models.ForeignKey(Attaque, on_delete=models.SET_NULL, null=True, blank=True, related_name='+')
    attaque2 = models.ForeignKey(Attaque, on_delete=models.SET_NULL, null=True, blank=True, related_name='+')
    attaque3 = models.ForeignKey(Attaque, on_delete=models.SET_NULL, null=True, blank=True, related_name='+')
    attaque4 = models.ForeignKey(Attaque, on_delete=models.SET_NULL, null=True, blank=True, related_name='+')
    iv_pv = champ_iv()
    iv_attaque = champ_iv()
    iv_defense = champ_iv()
    iv_att_spe = champ_iv()
    iv_def_spe = champ_iv()
    iv_vitesse = champ_iv()
    ev_pv = champ_ev()
    ev_attaque = champ_ev()
    ev_defense = champ_ev()
    ev_att_spe = champ_ev()
    ev_def_spe = champ_ev()
    ev_vitesse = champ_ev()

    class Meta:
        ordering = ['id']
        verbose_name = "membre d'équipe"

    def __str__(self) -> str:
        return self.nom

    @property
    def nom(self) -> str:
        return self.surnom or self.pokemon.nom

    @property
    def attaques(self) -> list[Attaque]:
        return [a for a in (self.attaque1, self.attaque2, self.attaque3, self.attaque4) if a is not None]

    @property
    def total_ev(self) -> int:
        return sum(getattr(self, f'ev_{stat}') for stat in STATS)

    def stat(self, nom: str) -> int:
        return calculer_stat(
            base=getattr(self.pokemon, nom),
            iv=getattr(self, f'iv_{nom}'),
            ev=getattr(self, f'ev_{nom}'),
            niveau=self.niveau,
            est_pv=nom == 'pv',
        )

    def stats(self) -> dict[str, int]:
        return {nom: self.stat(nom) for nom in STATS}

    def clean(self) -> None:
        if self.total_ev > TOTAL_EV_MAX:
            raise ValidationError(f'Le total des EV ne peut pas dépasser {TOTAL_EV_MAX} ({self.total_ev}).')
        if self.equipe_id and not self.pk and self.equipe.membres.count() >= TAILLE_MAX_EQUIPE:
            raise ValidationError(f'Une équipe contient au maximum {TAILLE_MAX_EQUIPE} Pokémon.')
