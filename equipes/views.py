from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import HttpRequest, HttpResponse
from django.shortcuts import redirect, render

from .forms import EquipeForm


@login_required
def liste_equipes(request: HttpRequest) -> HttpResponse:
    form = EquipeForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        equipe = form.save(commit=False)
        equipe.dresseur = request.user
        equipe.save()
        messages.success(request, f'Équipe « {equipe.nom} » créée.')
        return redirect('equipes:liste')
    equipes = request.user.equipes.prefetch_related('membres__pokemon')
    return render(request, 'equipes/liste.html', {'equipes': equipes, 'form': form})
