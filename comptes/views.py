from collections.abc import Callable
from functools import wraps

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.http import HttpRequest, HttpResponse
from django.shortcuts import redirect, render

from .forms import InscriptionForm
from .models import CodeInvitation


def admin_requis(vue: Callable[..., HttpResponse]) -> Callable[..., HttpResponse]:
    @login_required
    @wraps(vue)
    def verifiee(request: HttpRequest, *args, **kwargs) -> HttpResponse:
        if not request.user.est_admin:
            raise PermissionDenied
        return vue(request, *args, **kwargs)
    return verifiee


@admin_requis
def codes_invitation(request: HttpRequest) -> HttpResponse:
    if request.method == 'POST':
        code = CodeInvitation.objects.create(cree_par=request.user)
        messages.success(request, f'Nouveau code : {code.code}')
        return redirect('comptes:codes')
    codes = CodeInvitation.objects.select_related('cree_par', 'utilise_par')
    return render(request, 'comptes/codes.html', {'codes': codes})


def inscription(request: HttpRequest) -> HttpResponse:
    if request.user.is_authenticated:
        return redirect('pokedex:index')
    form = InscriptionForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        utilisateur = form.save()
        login(request, utilisateur)
        messages.success(request, f'Bienvenue {utilisateur.username} !')
        return redirect('pokedex:index')
    return render(request, 'comptes/inscription.html', {'form': form})


@login_required
def compte(request: HttpRequest) -> HttpResponse:
    return render(request, 'comptes/compte.html')
