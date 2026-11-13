from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.db import transaction

from .models import CodeInvitation, Utilisateur


class StyleBootstrap:
    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        for champ in self.fields.values():
            classe = 'form-select' if isinstance(champ.widget, forms.Select) else 'form-control'
            champ.widget.attrs.setdefault('class', classe)


class InscriptionForm(StyleBootstrap, UserCreationForm):
    code_invitation = forms.CharField(
        label="Code d'invitation", max_length=8, help_text='Code à 8 caractères fourni par un administrateur.'
    )

    class Meta(UserCreationForm.Meta):
        model = Utilisateur
        fields = ('username',)

    def clean_code_invitation(self) -> CodeInvitation:
        valeur = self.cleaned_data['code_invitation'].strip().upper()
        code = CodeInvitation.objects.filter(code=valeur, utilise_le__isnull=True).first()
        if code is None:
            raise forms.ValidationError("Code d'invitation invalide ou déjà utilisé.")
        return code

    @transaction.atomic
    def save(self, commit: bool = True) -> Utilisateur:
        code = CodeInvitation.objects.select_for_update().get(pk=self.cleaned_data['code_invitation'].pk)
        if not code.est_disponible:
            raise forms.ValidationError("Code d'invitation déjà utilisé.")
        utilisateur = super().save(commit=True)
        code.utiliser(utilisateur)
        return utilisateur
