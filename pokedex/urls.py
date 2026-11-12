from django.urls import path

from . import views

app_name = 'pokedex'

urlpatterns = [
    path('', views.index, name='index'),
    path('pokemon/<int:pk>/', views.detail, name='detail'),
    path('types/', views.liste_types, name='types'),
    path('attaques/', views.liste_attaques, name='attaques'),
    path('talents/', views.liste_talents, name='talents'),
]
