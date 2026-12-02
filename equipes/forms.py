from django import forms

from comptes.forms import StyleBootstrap

from .models import STATS, Equipe, MembreEquipe

LIBELLES_STATS = ('PV', 'Attaque', 'Défense', 'Att. Spé.', 'Déf. Spé.', 'Vitesse')


class EquipeForm(StyleBootstrap, forms.ModelForm):
    class Meta:
        model = Equipe
        fields = ['nom']
        labels = {'nom': "Nom de l'équipe"}


class MembreForm(StyleBootstrap, forms.ModelForm):
    class Meta:
        model = MembreEquipe
        fields = ['surnom', 'niveau', 'talent', 'attaque1', 'attaque2', 'attaque3', 'attaque4']
        fields += [f'iv_{s}' for s in STATS] + [f'ev_{s}' for s in STATS]
        labels = {
            'attaque1': 'Attaque 1', 'attaque2': 'Attaque 2', 'attaque3': 'Attaque 3', 'attaque4': 'Attaque 4',
            **{f'iv_{s}': libelle for s, libelle in zip(STATS, LIBELLES_STATS, strict=True)},
            **{f'ev_{s}': libelle for s, libelle in zip(STATS, LIBELLES_STATS, strict=True)},
        }

    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        pokemon = self.instance.pokemon
        self.fields['talent'].queryset = pokemon.talents.all()
        for nom in ('attaque1', 'attaque2', 'attaque3', 'attaque4'):
            self.fields[nom].queryset = pokemon.attaques.select_related('type').order_by('nom')
        for stat in STATS:
            self.fields[f'iv_{stat}'].widget.attrs.update(min=0, max=31)
            self.fields[f'ev_{stat}'].widget.attrs.update(min=0, max=252, step=4)

    def champs_iv(self) -> list:
        return [self[f'iv_{s}'] for s in STATS]

    def champs_ev(self) -> list:
        return [self[f'ev_{s}'] for s in STATS]

    def clean(self) -> dict:
        donnees = super().clean()
        attaques = [donnees.get(f'attaque{i}') for i in range(1, 5)]
        choisies = [a for a in attaques if a]
        if len(choisies) != len(set(choisies)):
            raise forms.ValidationError('Une même attaque ne peut pas être choisie deux fois.')
        if not choisies:
            raise forms.ValidationError('Choisis au moins une attaque.')
        return donnees
