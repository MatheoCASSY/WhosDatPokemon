import secrets

from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone


class Utilisateur(AbstractUser):
    class Role(models.TextChoices):
        ADMIN = 'admin', 'Administrateur'
        DRESSEUR = 'dresseur', 'Dresseur'

    role = models.CharField(max_length=10, choices=Role.choices, default=Role.DRESSEUR)

    @property
    def est_admin(self) -> bool:
        return self.role == self.Role.ADMIN

    def save(self, *args, **kwargs) -> None:
        if self.is_superuser:
            self.role = self.Role.ADMIN
        super().save(*args, **kwargs)


def nouveau_code() -> str:
    return secrets.token_hex(4).upper()


class CodeInvitation(models.Model):
    code = models.CharField(max_length=8, unique=True, default=nouveau_code, editable=False)
    cree_par = models.ForeignKey(Utilisateur, on_delete=models.CASCADE, related_name='codes_crees')
    cree_le = models.DateTimeField(auto_now_add=True)
    utilise_par = models.OneToOneField(
        Utilisateur, on_delete=models.SET_NULL, null=True, blank=True, related_name='code_invitation'
    )
    utilise_le = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-cree_le']
        verbose_name = "code d'invitation"

    def __str__(self) -> str:
        return self.code

    @property
    def est_disponible(self) -> bool:
        return self.utilise_le is None

    def utiliser(self, utilisateur: Utilisateur) -> None:
        self.utilise_par = utilisateur
        self.utilise_le = timezone.now()
        self.save(update_fields=['utilise_par', 'utilise_le'])
