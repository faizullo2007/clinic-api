from django.contrib import admin
from django.utils.html import format_html

from .models import AlbumPhoto, Announcement, Event, Promotion


class PublishedAdmin(admin.ModelAdmin):
    list_editable = ['is_published']
    search_fields = ['title']
    actions = ['publish', 'unpublish']

    @admin.action(description='Опубликовать выбранные')
    def publish(self, request, queryset):
        queryset.update(is_published=True)

    @admin.action(description='Снять с публикации')
    def unpublish(self, request, queryset):
        queryset.update(is_published=False)


@admin.register(Announcement)
class AnnouncementAdmin(PublishedAdmin):
    list_display = ['title', 'is_important', 'is_published', 'created_at']
    list_filter = ['is_important', 'is_published']


@admin.register(Event)
class EventAdmin(PublishedAdmin):
    list_display = ['title', 'event_date', 'place', 'is_published']
    list_filter = ['is_published']
    date_hierarchy = 'event_date'


@admin.register(Promotion)
class PromotionAdmin(PublishedAdmin):
    list_display = ['title', 'discount', 'valid_until', 'is_published']
    list_filter = ['is_published']


@admin.register(AlbumPhoto)
class AlbumPhotoAdmin(PublishedAdmin):
    list_display = ['preview', 'title', 'is_published', 'created_at']
    list_display_links = ['preview', 'title']

    @admin.display(description='фото')
    def preview(self, obj):
        return format_html('<img src="{}" style="height:50px;border-radius:4px">', obj.image.url)
