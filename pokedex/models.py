from django.db import models


class Type(models.Model):
    id = models.PositiveSmallIntegerField(primary_key=True)
    nom = models.CharField(max_length=30)
    code = models.CharField(max_length=30, unique=True)
    double_vers = models.ManyToManyField('self', symmetrical=False, blank=True, related_name='faible_a')
    moitie_vers = models.ManyToManyField('self', symmetrical=False, blank=True, related_name='resiste_a')
    aucun_vers = models.ManyToManyField('self', symmetrical=False, blank=True, related_name='immunise_a')

    class Meta:
        ordering = ['id']

    def __str__(self) -> str:
        return self.nom

    def efficacite_contre(self, cible: 'Type') -> float:
        if self.aucun_vers.filter(pk=cible.pk).exists():
            return 0.0
        if self.double_vers.filter(pk=cible.pk).exists():
            return 2.0
        if self.moitie_vers.filter(pk=cible.pk).exists():
            return 0.5
        return 1.0


class Talent(models.Model):
    id = models.PositiveSmallIntegerField(primary_key=True)
    nom = models.CharField(max_length=60)
    description = models.TextField(blank=True)

    class Meta:
        ordering = ['nom']

    def __str__(self) -> str:
        return self.nom
