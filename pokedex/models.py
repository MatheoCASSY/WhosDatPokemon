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


class Attaque(models.Model):
    class Categorie(models.TextChoices):
        PHYSIQUE = 'physique', 'Physique'
        SPECIALE = 'speciale', 'Spéciale'
        STATUT = 'statut', 'Statut'

    id = models.PositiveSmallIntegerField(primary_key=True)
    nom = models.CharField(max_length=60)
    type = models.ForeignKey(Type, on_delete=models.PROTECT, related_name='attaques')
    categorie = models.CharField(max_length=10, choices=Categorie.choices)
    puissance = models.PositiveSmallIntegerField(null=True, blank=True)
    precision = models.PositiveSmallIntegerField(null=True, blank=True)
    pp = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ['nom']

    def __str__(self) -> str:
        return self.nom

    @property
    def est_offensive(self) -> bool:
        return self.categorie != self.Categorie.STATUT and bool(self.puissance)


class Pokemon(models.Model):
    id = models.PositiveSmallIntegerField(primary_key=True)
    nom = models.CharField(max_length=60)
    sprite_url = models.URLField()
    taille = models.PositiveSmallIntegerField(help_text='En décimètres')
    poids = models.PositiveSmallIntegerField(help_text='En hectogrammes')
    type1 = models.ForeignKey(Type, on_delete=models.PROTECT, related_name='+')
    type2 = models.ForeignKey(Type, on_delete=models.PROTECT, null=True, blank=True, related_name='+')
    pv = models.PositiveSmallIntegerField()
    attaque = models.PositiveSmallIntegerField()
    defense = models.PositiveSmallIntegerField()
    att_spe = models.PositiveSmallIntegerField()
    def_spe = models.PositiveSmallIntegerField()
    vitesse = models.PositiveSmallIntegerField()
    talents = models.ManyToManyField(Talent, blank=True, related_name='pokemons')
    attaques = models.ManyToManyField(Attaque, blank=True, related_name='pokemons')

    class Meta:
        ordering = ['id']
        verbose_name = 'Pokémon'

    def __str__(self) -> str:
        return f'#{self.id:03d} {self.nom}'

    @property
    def types(self) -> list[Type]:
        return [t for t in (self.type1, self.type2) if t is not None]

    @property
    def total_stats(self) -> int:
        return self.pv + self.attaque + self.defense + self.att_spe + self.def_spe + self.vitesse

    @property
    def taille_m(self) -> float:
        return self.taille / 10

    @property
    def poids_kg(self) -> float:
        return self.poids / 10
