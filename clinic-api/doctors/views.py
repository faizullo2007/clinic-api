from datetime import date

from django.db.models import Avg, Count, Q
from django.utils import timezone
from rest_framework import serializers, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from appointments.models import Appointment
from appointments.serializers import AppointmentSerializer, ReviewSerializer
from clinic.permissions import IsContentManagerOrReadOnly, IsReception, is_content_manager

from .models import Doctor, Specialty
from .serializers import DoctorSerializer, SpecialtySerializer


class SpecialtyViewSet(viewsets.ModelViewSet):
    serializer_class = SpecialtySerializer
    permission_classes = [IsContentManagerOrReadOnly]
    pagination_class = None
    search_fields = ['name']

    def get_queryset(self):
        return Specialty.objects.annotate(
            doctors_count=Count('doctors', filter=Q(doctors__is_active=True))).order_by('name')


class DoctorViewSet(viewsets.ModelViewSet):
    serializer_class = DoctorSerializer
    permission_classes = [IsContentManagerOrReadOnly]
    search_fields = ['full_name', 'specialty__name']
    ordering_fields = ['full_name', 'experience_years', 'rating']

    def get_queryset(self):
        qs = (Doctor.objects.select_related('specialty')
              .annotate(rating=Avg('appointments__rating'),
                        reviews_count=Count('appointments__rating'))
              .order_by('full_name'))
        if not is_content_manager(self.request.user):
            qs = qs.filter(is_active=True)
        specialty = self.request.query_params.get('specialty')
        if specialty:
            qs = qs.filter(specialty_id=specialty)
        return qs

    @action(detail=True, methods=['get'], permission_classes=[AllowAny])
    def slots(self, request, pk=None):
        doctor = self.get_object()
        try:
            day = date.fromisoformat(request.query_params.get('date', ''))
        except ValueError:
            raise serializers.ValidationError({'date': 'Передайте дату в формате ГГГГ-ММ-ДД.'})

        now = timezone.localtime()
        if day < now.date() or not doctor.works_on(day):
            return Response({'date': day, 'works': False, 'slots': []})

        busy = set(Appointment.objects.filter(doctor=doctor, date=day)
                   .values_list('time', flat=True))
        slots = [t.strftime('%H:%M') for t in doctor.all_slots()
                 if t not in busy and not (day == now.date() and t <= now.time())]
        return Response({'date': day, 'works': True, 'slots': slots})

    @action(detail=True, methods=['get'], permission_classes=[AllowAny])
    def reviews(self, request, pk=None):
        doctor = self.get_object()
        qs = (Appointment.objects.filter(doctor=doctor, rating__isnull=False)
              .select_related('patient').order_by('-date'))
        page = self.paginate_queryset(qs)
        return self.get_paginated_response(ReviewSerializer(page, many=True).data)

    @action(detail=True, methods=['get'], permission_classes=[IsReception])
    def history(self, request, pk=None):
        doctor = self.get_object()
        qs = (Appointment.objects.filter(doctor=doctor)
              .select_related('patient', 'doctor__specialty'))
        page = self.paginate_queryset(qs)
        serializer = AppointmentSerializer(page, many=True, context={'request': request})
        return self.get_paginated_response(serializer.data)
