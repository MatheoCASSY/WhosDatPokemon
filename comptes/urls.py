from django.urls import path

from . import views

app_name = 'comptes'

urlpatterns = [
    path('codes/', views.codes_invitation, name='codes'),
]
