from django.utils import timezone
from rest_framework import viewsets

from clinic.permissions import IsContentManagerOrReadOnly, is_content_manager

from .models import AlbumPhoto, Announcement, Event, Promotion
from .serializers import (AlbumPhotoSerializer, AnnouncementSerializer,
                          EventSerializer, PromotionSerializer)


class ContentViewSet(viewsets.ModelViewSet):
    permission_classes = [IsContentManagerOrReadOnly]
    search_fields = ['title']

    def get_queryset(self):
        qs = self.queryset.all()
        if not is_content_manager(self.request.user):
            qs = qs.filter(is_published=True)
        return qs


class AnnouncementViewSet(ContentViewSet):
    queryset = Announcement.objects.all()
    serializer_class = AnnouncementSerializer
    search_fields = ['title', 'text']


class EventViewSet(ContentViewSet):
    queryset = Event.objects.all()
    serializer_class = EventSerializer

    def get_queryset(self):
        qs = super().get_queryset()
        if self.request.query_params.get('upcoming') == 'true':
            qs = qs.filter(event_date__gte=timezone.now())
        return qs


class PromotionViewSet(ContentViewSet):
    queryset = Promotion.objects.all()
    serializer_class = PromotionSerializer

    def get_queryset(self):
        qs = super().get_queryset()
        if self.request.query_params.get('active') == 'true':
            qs = qs.filter(valid_until__gte=timezone.localdate())
        return qs


class AlbumPhotoViewSet(ContentViewSet):
    queryset = AlbumPhoto.objects.all()
    serializer_class = AlbumPhotoSerializer
