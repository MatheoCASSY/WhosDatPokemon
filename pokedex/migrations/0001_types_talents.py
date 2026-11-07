from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = [
    ]

    operations = [
        migrations.CreateModel(
            name='Talent',
            fields=[
                ('id', models.PositiveSmallIntegerField(primary_key=True, serialize=False)),
                ('nom', models.CharField(max_length=60)),
                ('description', models.TextField(blank=True)),
            ],
            options={
                'ordering': ['nom'],
            },
        ),
        migrations.CreateModel(
            name='Type',
            fields=[
                ('id', models.PositiveSmallIntegerField(primary_key=True, serialize=False)),
                ('nom', models.CharField(max_length=30)),
                ('code', models.CharField(max_length=30, unique=True)),
                ('aucun_vers', models.ManyToManyField(blank=True, related_name='immunise_a', to='pokedex.type')),
                ('double_vers', models.ManyToManyField(blank=True, related_name='faible_a', to='pokedex.type')),
                ('moitie_vers', models.ManyToManyField(blank=True, related_name='resiste_a', to='pokedex.type')),
            ],
            options={
                'ordering': ['id'],
            },
        ),
    ]
