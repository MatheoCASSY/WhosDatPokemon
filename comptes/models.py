from django.contrib.auth.models import AbstractUser
from django.db import models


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
