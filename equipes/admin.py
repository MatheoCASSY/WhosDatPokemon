from django.contrib import admin

from .models import Equipe, MembreEquipe


class MembreInline(admin.TabularInline):
    model = MembreEquipe
    extra = 0
    fields = ('pokemon', 'surnom', 'niveau', 'talent', 'attaque1', 'attaque2', 'attaque3', 'attaque4')
    autocomplete_fields = ('pokemon',)


@admin.register(Equipe)
class EquipeAdmin(admin.ModelAdmin):
    list_display = ('nom', 'dresseur', 'creee_le')
    list_filter = ('dresseur',)
    inlines = [MembreInline]
