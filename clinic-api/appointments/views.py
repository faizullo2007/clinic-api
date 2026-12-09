from django.db.models import Avg, Count, Q
from django.utils import timezone
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from clinic.permissions import IsOwnerOrReception, IsReception, is_reception

from .models import Appointment
from .serializers import AppointmentSerializer, RateSerializer


class AppointmentViewSet(viewsets.ModelViewSet):
    serializer_class = AppointmentSerializer
    permission_classes = [IsAuthenticated, IsOwnerOrReception]
    search_fields = ['reason', 'doctor__full_name', 'patient__last_name', 'patient__first_name']
    ordering_fields = ['date', 'time', 'rating', 'created_at']

    def get_queryset(self):
        user = self.request.user
        params = self.request.query_params
        qs = Appointment.objects.select_related('patient', 'doctor__specialty')

        if is_reception(user):
            for field in ('patient', 'doctor', 'status', 'date'):
                if params.get(field):
                    qs = qs.filter(**{field: params[field]})
            if params.get('rated') == 'true':
                qs = qs.filter(rating__isnull=False)
        else:
            qs = qs.filter(patient=user)

        now = timezone.localtime()
        upcoming = Q(date__gt=now.date()) | Q(date=now.date(), time__gt=now.time())
        period = params.get('period')
        if period == 'upcoming':
            qs = qs.filter(upcoming).order_by('date', 'time')
        elif period == 'past':
            qs = qs.exclude(upcoming)
        return qs

    def perform_create(self, serializer):
        serializer.save(patient=self.request.user)

    def perform_update(self, serializer):
        if not is_reception(self.request.user) and serializer.instance.is_past:
            raise PermissionDenied('Прошедший приём изменить нельзя.')
        serializer.save()

    def perform_destroy(self, instance):
        if not is_reception(self.request.user) and not instance.can_cancel:
            raise PermissionDenied('Прошедший приём удалить нельзя — он остаётся в истории.')
        instance.delete()

    @action(detail=True, methods=['post'])
    def rate(self, request, pk=None):
        appointment = self.get_object()
        if appointment.patient_id != request.user.id:
            raise PermissionDenied('Оценить можно только свой приём.')
        if not appointment.can_rate:
            return Response({'detail': 'Этот приём пока нельзя оценить.'},
                            status=status.HTTP_400_BAD_REQUEST)

        serializer = RateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        appointment.rating = serializer.validated_data['rating']
        appointment.review = serializer.validated_data.get('review', '')
        if appointment.status == Appointment.Status.SCHEDULED:
            appointment.status = Appointment.Status.COMPLETED
        appointment.save()
        return Response(self.get_serializer(appointment).data)

    @action(detail=False, methods=['get'], permission_classes=[IsReception])
    def stats(self, request):
        today = timezone.localdate()
        qs = Appointment.objects.all()
        by_doctor = (qs.values('doctor__id', 'doctor__full_name')
                     .annotate(total=Count('id'), avg_rating=Avg('rating'))
                     .order_by('-total'))
        return Response({
            'total': qs.count(),
            'today': qs.filter(date=today).count(),
            'upcoming': qs.filter(date__gte=today, status=Appointment.Status.SCHEDULED).count(),
            'average_rating': qs.aggregate(avg=Avg('rating'))['avg'],
            'by_doctor': [
                {'id': row['doctor__id'], 'doctor': row['doctor__full_name'],
                 'total': row['total'],
                 'avg_rating': round(row['avg_rating'], 2) if row['avg_rating'] else None}
                for row in by_doctor
            ],
        })
