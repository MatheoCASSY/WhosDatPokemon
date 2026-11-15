from django.core.cache import cache
from django.test import TestCase
from django.urls import reverse

from .forms import TENTATIVES_MAX
from .models import CodeInvitation, Utilisateur

MOT_DE_PASSE = 'Pikachu-2026!'


class ComptesTests(TestCase):
    def setUp(self) -> None:
        cache.clear()
        self.admin = Utilisateur.objects.create_superuser('chen', password=MOT_DE_PASSE)
        self.dresseur = Utilisateur.objects.create_user('ondine', password=MOT_DE_PASSE)

    def inscrire(self, nom: str, code: str):
        return self.client.post(reverse('comptes:inscription'), {
            'username': nom, 'password1': MOT_DE_PASSE, 'password2': MOT_DE_PASSE, 'code_invitation': code,
        })

    def test_roles(self) -> None:
        self.assertTrue(self.admin.est_admin)
        self.assertFalse(self.dresseur.est_admin)

    def test_inscription_avec_code_et_bcrypt(self) -> None:
        code = CodeInvitation.objects.create(cree_par=self.admin)
        self.assertRedirects(self.inscrire('sacha', code.code.lower()), reverse('pokedex:index'))
        sacha = Utilisateur.objects.get(username='sacha')
        self.assertTrue(sacha.password.startswith('bcrypt_sha256$'))
        self.assertEqual(sacha.role, Utilisateur.Role.DRESSEUR)
        code.refresh_from_db()
        self.assertEqual(code.utilise_par, sacha)

    def test_inscription_refusee_sans_code_valide(self) -> None:
        self.inscrire('sacha', 'FAUX0000')
        self.assertFalse(Utilisateur.objects.filter(username='sacha').exists())

    def test_code_utilisable_une_seule_fois(self) -> None:
        code = CodeInvitation.objects.create(cree_par=self.admin)
        self.inscrire('sacha', code.code)
        self.client.logout()
        self.inscrire('pierre', code.code)
        self.assertFalse(Utilisateur.objects.filter(username='pierre').exists())

    def test_codes_reserves_aux_admins(self) -> None:
        self.client.force_login(self.dresseur)
        self.assertEqual(self.client.post(reverse('comptes:codes')).status_code, 403)
        self.client.force_login(self.admin)
        self.client.post(reverse('comptes:codes'))
        self.assertEqual(CodeInvitation.objects.filter(cree_par=self.admin).count(), 1)

    def test_connexion_et_deconnexion(self) -> None:
        reponse = self.client.post(reverse('comptes:connexion'), {'username': 'ondine', 'password': MOT_DE_PASSE})
        self.assertRedirects(reponse, reverse('pokedex:index'))
        self.assertEqual(self.client.get(reverse('comptes:compte')).status_code, 200)
        self.client.post(reverse('comptes:deconnexion'))
        self.assertEqual(self.client.get(reverse('comptes:compte')).status_code, 302)

    def test_blocage_apres_trop_d_echecs(self) -> None:
        for _ in range(TENTATIVES_MAX):
            self.client.post(reverse('comptes:connexion'), {'username': 'ondine', 'password': 'faux'})
        reponse = self.client.post(reverse('comptes:connexion'), {'username': 'ondine', 'password': MOT_DE_PASSE})
        self.assertEqual(reponse.status_code, 200)
        self.assertFalse(reponse.wsgi_request.user.is_authenticated)

    def test_page_compte_protegee(self) -> None:
        reponse = self.client.get(reverse('comptes:compte'))
        self.assertRedirects(reponse, f"{reverse('comptes:connexion')}?next={reverse('comptes:compte')}")
