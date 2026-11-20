from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('pokedex.urls')),
    path('compte/', include('comptes.urls')),
    path('equipes/', include('equipes.urls')),
    path('combat/', include('combat.urls')),
]
