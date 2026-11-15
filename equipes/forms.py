from django import forms

from comptes.forms import StyleBootstrap

from .models import Equipe


class EquipeForm(StyleBootstrap, forms.ModelForm):
    class Meta:
        model = Equipe
        fields = ['nom']
        labels = {'nom': "Nom de l'équipe"}
