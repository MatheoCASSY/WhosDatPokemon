from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.core.cache import cache
from django.db import transaction

from .models import CodeInvitation, Utilisateur

TENTATIVES_MAX = 5
BLOCAGE_SECONDES = 15 * 60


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


class ConnexionForm(StyleBootstrap, AuthenticationForm):
    error_messages = {
        **AuthenticationForm.error_messages,
        'trop_de_tentatives': 'Trop de tentatives échouées. Réessaie dans %(minutes)s minutes.',
    }

    def cle_tentatives(self) -> str:
        meta = self.request.META if self.request else {}
        ip = meta.get('HTTP_CF_CONNECTING_IP') or meta.get('REMOTE_ADDR', '')
        return f"connexion:{ip}:{self.data.get('username', '').lower()}"

    def clean(self) -> dict:
        cle = self.cle_tentatives()
        if cache.get(cle, 0) >= TENTATIVES_MAX:
            raise forms.ValidationError(
                self.error_messages['trop_de_tentatives'],
                code='trop_de_tentatives',
                params={'minutes': BLOCAGE_SECONDES // 60},
            )
        try:
            donnees = super().clean()
        except forms.ValidationError:
            cache.set(cle, cache.get(cle, 0) + 1, BLOCAGE_SECONDES)
            raise
        cache.delete(cle)
        return donnees
