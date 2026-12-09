from django.contrib import admin
from django.db.models import Avg
from django.utils.html import format_html

from .models import Doctor, Specialty


class DoctorInline(admin.TabularInline):
    model = Doctor
    fields = ['full_name', 'cabinet', 'is_active']
    extra = 0
    show_change_link = True


@admin.register(Specialty)
class SpecialtyAdmin(admin.ModelAdmin):
    list_display = ['name', 'doctors_total']
    search_fields = ['name']
    inlines = [DoctorInline]

    @admin.display(description='врачей')
    def doctors_total(self, obj):
        return obj.doctors.count()


@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display = ['preview', 'full_name', 'specialty', 'cabinet', 'experience_years',
                    'avg_rating', 'is_active']
    list_display_links = ['preview', 'full_name']
    list_filter = ['specialty', 'is_active']
    list_editable = ['is_active']
    search_fields = ['full_name']
    fieldsets = (
        (None, {'fields': ('full_name', 'specialty', 'photo', 'bio', 'experience_years', 'cabinet')}),
        ('График приёма', {'fields': ('work_days', 'work_start', 'work_end', 'slot_minutes', 'is_active')}),
    )

    def get_queryset(self, request):
        return super().get_queryset(request).annotate(_rating=Avg('appointments__rating'))

    @admin.display(description='фото')
    def preview(self, obj):
        if obj.photo:
            return format_html('<img src="{}" style="height:40px;border-radius:4px">', obj.photo.url)
        return '—'

    @admin.display(description='оценка', ordering='_rating')
    def avg_rating(self, obj):
        return round(obj._rating, 1) if obj._rating else '—'
