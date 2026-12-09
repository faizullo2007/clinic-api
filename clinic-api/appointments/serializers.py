from django.utils import timezone
from rest_framework import serializers

from clinic.permissions import is_reception

from .models import Appointment


class AppointmentSerializer(serializers.ModelSerializer):
    patient_name = serializers.CharField(source='patient.get_full_name', read_only=True)
    doctor_name = serializers.CharField(source='doctor.full_name', read_only=True)
    specialty = serializers.CharField(source='doctor.specialty.name', read_only=True)
    cabinet = serializers.CharField(source='doctor.cabinet', read_only=True)
    time = serializers.TimeField(format='%H:%M')
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    is_past = serializers.BooleanField(read_only=True)
    can_cancel = serializers.BooleanField(read_only=True)
    can_rate = serializers.BooleanField(read_only=True)

    class Meta:
        model = Appointment
        fields = ['id', 'patient', 'patient_name', 'doctor', 'doctor_name', 'specialty',
                  'cabinet', 'date', 'time', 'reason', 'status', 'status_display',
                  'rating', 'review', 'is_past', 'can_cancel', 'can_rate', 'created_at']
        read_only_fields = ['patient', 'rating', 'review', 'created_at']
        validators = []

    def validate_reason(self, value):
        if len(value.strip()) < 5:
            raise serializers.ValidationError('Опишите причину посещения подробнее.')
        return value.strip()

    def validate(self, attrs):
        request = self.context['request']
        instance = self.instance

        if 'status' in attrs and not is_reception(request.user):
            raise serializers.ValidationError({'status': 'Статус меняет только регистратура.'})

        doctor = attrs.get('doctor', getattr(instance, 'doctor', None))
        day = attrs.get('date', getattr(instance, 'date', None))
        time = attrs.get('time', getattr(instance, 'time', None))

        slot_changed = instance is None or any(
            key in attrs and attrs[key] != getattr(instance, key)
            for key in ('doctor', 'date', 'time'))
        if slot_changed:
            self._check_slot(doctor, day, time, request.user)
        return attrs

    def _check_slot(self, doctor, day, time, user):
        if not doctor.is_active:
            raise serializers.ValidationError({'doctor': 'Врач сейчас не принимает.'})

        now = timezone.localtime()
        if day < now.date() or (day == now.date() and time <= now.time()):
            raise serializers.ValidationError({'date': 'Нельзя записаться на прошедшее время.'})

        if not doctor.works_on(day):
            raise serializers.ValidationError({'date': 'В этот день врач не принимает.'})

        if time not in doctor.all_slots():
            raise serializers.ValidationError({'time': 'Выберите время из расписания врача.'})

        others = Appointment.objects.exclude(pk=getattr(self.instance, 'pk', None))
        if others.filter(doctor=doctor, date=day, time=time).exists():
            raise serializers.ValidationError({'time': 'Это время уже занято.'})

        patient = self.instance.patient if self.instance else user
        if others.filter(patient=patient, date=day, time=time).exists():
            raise serializers.ValidationError({'time': 'У вас уже есть запись на это время.'})


class RateSerializer(serializers.Serializer):
    rating = serializers.IntegerField(min_value=1, max_value=5)
    review = serializers.CharField(required=False, allow_blank=True, max_length=1000)


class ReviewSerializer(serializers.ModelSerializer):
    patient_name = serializers.CharField(source='patient.first_name', read_only=True)

    class Meta:
        model = Appointment
        fields = ['id', 'patient_name', 'date', 'rating', 'review']
