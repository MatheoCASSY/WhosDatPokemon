from django.urls import path

from . import views

app_name = 'equipes'

urlpatterns = [
    path('', views.liste_equipes, name='liste'),
    path('<int:pk>/', views.detail_equipe, name='detail'),
    path('<int:pk>/supprimer/', views.supprimer_equipe, name='supprimer'),
    path('membre/<int:pk>/retirer/', views.retirer_membre, name='retirer_membre'),
]
