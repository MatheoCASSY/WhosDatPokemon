from django.urls import path

from . import views

app_name = 'equipes'

urlpatterns = [
    path('', views.liste_equipes, name='liste'),
    path('<int:pk>/', views.detail_equipe, name='detail'),
    path('<int:pk>/supprimer/', views.supprimer_equipe, name='supprimer'),
    path('ajouter/<int:pokemon_pk>/', views.ajouter_membre, name='ajouter_membre'),
    path('membre/<int:pk>/', views.detail_membre, name='membre'),
    path('membre/<int:pk>/retirer/', views.retirer_membre, name='retirer_membre'),
]
