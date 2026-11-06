import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('pokedex', '0001_types_talents'),
    ]

    operations = [
        migrations.CreateModel(
            name='Attaque',
            fields=[
                ('id', models.PositiveSmallIntegerField(primary_key=True, serialize=False)),
                ('nom', models.CharField(max_length=60)),
                ('categorie', models.CharField(choices=[('physique', 'Physique'), ('speciale', 'Spéciale'), ('statut', 'Statut')], max_length=10)),
                ('puissance', models.PositiveSmallIntegerField(blank=True, null=True)),
                ('precision', models.PositiveSmallIntegerField(blank=True, null=True)),
                ('pp', models.PositiveSmallIntegerField(default=0)),
                ('type', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='attaques', to='pokedex.type')),
            ],
            options={
                'ordering': ['nom'],
            },
        ),
        migrations.CreateModel(
            name='Pokemon',
            fields=[
                ('id', models.PositiveSmallIntegerField(primary_key=True, serialize=False)),
                ('nom', models.CharField(max_length=60)),
                ('sprite_url', models.URLField()),
                ('taille', models.PositiveSmallIntegerField(help_text='En décimètres')),
                ('poids', models.PositiveSmallIntegerField(help_text='En hectogrammes')),
                ('pv', models.PositiveSmallIntegerField()),
                ('attaque', models.PositiveSmallIntegerField()),
                ('defense', models.PositiveSmallIntegerField()),
                ('att_spe', models.PositiveSmallIntegerField()),
                ('def_spe', models.PositiveSmallIntegerField()),
                ('vitesse', models.PositiveSmallIntegerField()),
                ('attaques', models.ManyToManyField(blank=True, related_name='pokemons', to='pokedex.attaque')),
                ('talents', models.ManyToManyField(blank=True, related_name='pokemons', to='pokedex.talent')),
                ('type1', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='+', to='pokedex.type')),
                ('type2', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name='+', to='pokedex.type')),
            ],
            options={
                'verbose_name': 'Pokémon',
                'ordering': ['id'],
            },
        ),
    ]
