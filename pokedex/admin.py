from django.contrib import admin

from .models import Attaque, Pokemon, Talent, Type


@admin.register(Type)
class TypeAdmin(admin.ModelAdmin):
    list_display = ('id', 'nom', 'code')
    search_fields = ('nom', 'code')
    filter_horizontal = ('double_vers', 'moitie_vers', 'aucun_vers')


@admin.register(Talent)
class TalentAdmin(admin.ModelAdmin):
    list_display = ('id', 'nom')
    search_fields = ('nom',)


@admin.register(Attaque)
class AttaqueAdmin(admin.ModelAdmin):
    list_display = ('id', 'nom', 'type', 'categorie', 'puissance', 'precision', 'pp')
    list_filter = ('type', 'categorie')
    search_fields = ('nom',)


@admin.register(Pokemon)
class PokemonAdmin(admin.ModelAdmin):
    list_display = ('id', 'nom', 'type1', 'type2', 'total_stats')
    list_filter = ('type1',)
    search_fields = ('nom',)
    filter_horizontal = ('talents', 'attaques')
