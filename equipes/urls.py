from django.urls import path

from . import views

app_name = 'equipes'

urlpatterns = [
    path('', views.liste_equipes, name='liste'),
]
