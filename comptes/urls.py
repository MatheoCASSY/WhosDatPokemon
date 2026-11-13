from django.urls import path

from . import views

app_name = 'comptes'

urlpatterns = [
    path('inscription/', views.inscription, name='inscription'),
    path('codes/', views.codes_invitation, name='codes'),
]
