from rest_framework import serializers

from .models import Doctor, Specialty


class SpecialtySerializer(serializers.ModelSerializer):
    doctors_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Specialty
        fields = ['id', 'name', 'description', 'doctors_count']


class DoctorSerializer(serializers.ModelSerializer):
    specialty_name = serializers.CharField(source='specialty.name', read_only=True)
    rating = serializers.FloatField(read_only=True)
    reviews_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Doctor
        fields = ['id', 'full_name', 'specialty', 'specialty_name', 'photo', 'bio',
                  'experience_years', 'cabinet', 'work_days', 'work_start', 'work_end',
                  'slot_minutes', 'is_active', 'rating', 'reviews_count']

    def validate_work_days(self, value):
        days = [d.strip() for d in value.split(',') if d.strip()]
        if not days or any(not d.isdigit() or int(d) > 6 for d in days):
            raise serializers.ValidationError('Укажите дни числами 0–6 через запятую.')
        return ','.join(days)

    def validate(self, attrs):
        start = attrs.get('work_start', getattr(self.instance, 'work_start', None))
        end = attrs.get('work_end', getattr(self.instance, 'work_end', None))
        if start and end and start >= end:
            raise serializers.ValidationError({'work_end': 'Конец приёма должен быть позже начала.'})
        return attrs
