from django.contrib import admin

from .models import Appointment


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ['date', 'time', 'patient', 'doctor', 'status', 'rating', 'short_reason']
    list_filter = ['status', 'doctor__specialty', 'doctor', 'date', 'rating']
    search_fields = ['patient__last_name', 'patient__first_name', 'patient__username',
                     'doctor__full_name', 'reason']
    date_hierarchy = 'date'
    list_select_related = ['patient', 'doctor']
    autocomplete_fields = ['patient', 'doctor']
    readonly_fields = ['created_at']
    fieldsets = (
        ('Приём', {'fields': ('patient', 'doctor', 'date', 'time', 'reason', 'status')}),
        ('Оценка пациента', {'fields': ('rating', 'review')}),
        (None, {'fields': ('created_at',)}),
    )

    @admin.display(description='причина')
    def short_reason(self, obj):
        return obj.reason[:40] + ('…' if len(obj.reason) > 40 else '')
