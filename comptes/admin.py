from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import CodeInvitation, Utilisateur


@admin.register(Utilisateur)
class UtilisateurAdmin(UserAdmin):
    list_display = ('username', 'role', 'is_active', 'date_joined')
    list_filter = ('role', 'is_active')
    fieldsets = UserAdmin.fieldsets + (('Rôle', {'fields': ('role',)}),)


@admin.register(CodeInvitation)
class CodeInvitationAdmin(admin.ModelAdmin):
    list_display = ('code', 'cree_par', 'cree_le', 'utilise_par', 'utilise_le')
    readonly_fields = ('code', 'cree_par', 'cree_le', 'utilise_par', 'utilise_le')
    fields = readonly_fields

    def save_model(self, request, obj, form, change) -> None:
        if not change:
            obj.cree_par = request.user
        super().save_model(request, obj, form, change)
