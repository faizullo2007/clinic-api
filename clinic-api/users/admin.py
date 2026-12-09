from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .models import User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ['username', 'get_full_name', 'email', 'phone', 'is_staff', 'date_joined']
    list_filter = ['is_staff', 'is_superuser', 'groups']
    search_fields = ['username', 'first_name', 'last_name', 'email', 'phone']
    fieldsets = BaseUserAdmin.fieldsets + (
        ('Контакты пациента', {'fields': ('phone', 'birth_date')}),
    )
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        ('Данные', {'fields': ('email', 'first_name', 'last_name', 'phone')}),
    )

    @admin.display(description='ФИО')
    def get_full_name(self, obj):
        return obj.get_full_name()
