import django.core.validators
import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        ('pokedex', '0002_attaques_pokemons'),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name='Equipe',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('nom', models.CharField(max_length=40)),
                ('creee_le', models.DateTimeField(auto_now_add=True)),
                ('dresseur', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='equipes', to=settings.AUTH_USER_MODEL)),
            ],
            options={
                'ordering': ['creee_le'],
            },
        ),
        migrations.CreateModel(
            name='MembreEquipe',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('surnom', models.CharField(blank=True, max_length=20)),
                ('niveau', models.PositiveSmallIntegerField(default=50, validators=[django.core.validators.MinValueValidator(1), django.core.validators.MaxValueValidator(100)])),
                ('iv_pv', models.PositiveSmallIntegerField(default=31, validators=[django.core.validators.MaxValueValidator(31)])),
                ('iv_attaque', models.PositiveSmallIntegerField(default=31, validators=[django.core.validators.MaxValueValidator(31)])),
                ('iv_defense', models.PositiveSmallIntegerField(default=31, validators=[django.core.validators.MaxValueValidator(31)])),
                ('iv_att_spe', models.PositiveSmallIntegerField(default=31, validators=[django.core.validators.MaxValueValidator(31)])),
                ('iv_def_spe', models.PositiveSmallIntegerField(default=31, validators=[django.core.validators.MaxValueValidator(31)])),
                ('iv_vitesse', models.PositiveSmallIntegerField(default=31, validators=[django.core.validators.MaxValueValidator(31)])),
                ('ev_pv', models.PositiveSmallIntegerField(default=0, validators=[django.core.validators.MaxValueValidator(252)])),
                ('ev_attaque', models.PositiveSmallIntegerField(default=0, validators=[django.core.validators.MaxValueValidator(252)])),
                ('ev_defense', models.PositiveSmallIntegerField(default=0, validators=[django.core.validators.MaxValueValidator(252)])),
                ('ev_att_spe', models.PositiveSmallIntegerField(default=0, validators=[django.core.validators.MaxValueValidator(252)])),
                ('ev_def_spe', models.PositiveSmallIntegerField(default=0, validators=[django.core.validators.MaxValueValidator(252)])),
                ('ev_vitesse', models.PositiveSmallIntegerField(default=0, validators=[django.core.validators.MaxValueValidator(252)])),
                ('attaque1', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='+', to='pokedex.attaque')),
                ('attaque2', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='+', to='pokedex.attaque')),
                ('attaque3', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='+', to='pokedex.attaque')),
                ('attaque4', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='+', to='pokedex.attaque')),
                ('equipe', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='membres', to='equipes.equipe')),
                ('pokemon', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='+', to='pokedex.pokemon')),
                ('talent', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='+', to='pokedex.talent')),
            ],
            options={
                'verbose_name': "membre d'équipe",
                'ordering': ['id'],
            },
        ),
    ]
