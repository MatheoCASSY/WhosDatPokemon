from django import forms

from comptes.forms import StyleBootstrap
from equipes.models import Equipe


class ChoixCombatForm(StyleBootstrap, forms.Form):
    equipe = forms.ModelChoiceField(queryset=Equipe.objects.none(), label='Ton équipe', empty_label=None)
    adversaire = forms.ModelChoiceField(
        queryset=Equipe.objects.none(),
        label='Adversaire (IA)',
        required=False,
        empty_label='Équipe aléatoire de 5 Pokémon (niv. 50)',
    )

    def __init__(self, dresseur, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        equipes = dresseur.equipes.filter(membres__isnull=False).distinct()
        self.fields['equipe'].queryset = equipes
        self.fields['adversaire'].queryset = equipes
