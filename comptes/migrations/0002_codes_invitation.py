import comptes.models
import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('comptes', '0001_utilisateur'),
    ]

    operations = [
        migrations.CreateModel(
            name='CodeInvitation',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('code', models.CharField(default=comptes.models.nouveau_code, editable=False, max_length=8, unique=True)),
                ('cree_le', models.DateTimeField(auto_now_add=True)),
                ('utilise_le', models.DateTimeField(blank=True, null=True)),
                ('cree_par', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='codes_crees', to=settings.AUTH_USER_MODEL)),
                ('utilise_par', models.OneToOneField(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='code_invitation', to=settings.AUTH_USER_MODEL)),
            ],
            options={
                'verbose_name': "code d'invitation",
                'ordering': ['-cree_le'],
            },
        ),
    ]
