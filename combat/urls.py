from django.urls import path

from . import views

app_name = 'combat'

urlpatterns = [
    path('', views.choix, name='choix'),
    path('tour/', views.tour, name='tour'),
    path('quitter/', views.quitter, name='quitter'),
]
