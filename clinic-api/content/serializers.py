from rest_framework import serializers

from .models import AlbumPhoto, Announcement, Event, Promotion


class AnnouncementSerializer(serializers.ModelSerializer):
    class Meta:
        model = Announcement
        fields = ['id', 'title', 'text', 'is_important', 'is_published', 'created_at']


class EventSerializer(serializers.ModelSerializer):
    class Meta:
        model = Event
        fields = ['id', 'title', 'description', 'event_date', 'place', 'image',
                  'is_published', 'created_at']


class PromotionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Promotion
        fields = ['id', 'title', 'description', 'discount', 'valid_until', 'image',
                  'is_published', 'created_at']

    def validate_discount(self, value):
        if not 1 <= value <= 100:
            raise serializers.ValidationError('Скидка должна быть от 1 до 100%.')
        return value


class AlbumPhotoSerializer(serializers.ModelSerializer):
    class Meta:
        model = AlbumPhoto
        fields = ['id', 'title', 'image', 'description', 'is_published', 'created_at']
