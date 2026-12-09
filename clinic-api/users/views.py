from django.contrib.auth import get_user_model
from django.db.models import Count
from rest_framework import mixins, status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework_simplejwt.views import TokenObtainPairView

from appointments.models import Appointment
from appointments.serializers import AppointmentSerializer
from clinic.permissions import IsReception

from .serializers import (ClinicTokenSerializer, PatientSerializer,
                          ProfileSerializer, RegisterSerializer)

User = get_user_model()


class LoginView(TokenObtainPairView):
    serializer_class = ClinicTokenSerializer


class AuthViewSet(viewsets.GenericViewSet):
    queryset = User.objects.all()
    serializer_class = ProfileSerializer

    @action(detail=False, methods=['post'], permission_classes=[AllowAny],
            serializer_class=RegisterSerializer)
    def register(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response(ProfileSerializer(user).data, status=status.HTTP_201_CREATED)

    @action(detail=False, methods=['get', 'put', 'patch'], permission_classes=[IsAuthenticated])
    def me(self, request):
        if request.method == 'GET':
            return Response(self.get_serializer(request.user).data)
        serializer = self.get_serializer(request.user, data=request.data,
                                         partial=request.method == 'PATCH')
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)


class PatientViewSet(mixins.ListModelMixin, mixins.RetrieveModelMixin,
                     viewsets.GenericViewSet):
    serializer_class = PatientSerializer
    permission_classes = [IsReception]
    search_fields = ['username', 'first_name', 'last_name', 'email', 'phone']
    ordering_fields = ['last_name', 'date_joined', 'appointments_count']

    def get_queryset(self):
        return (User.objects.filter(is_staff=False)
                .annotate(appointments_count=Count('appointments'))
                .order_by('last_name', 'first_name'))

    @action(detail=True, methods=['get'])
    def history(self, request, pk=None):
        patient = self.get_object()
        visits = (Appointment.objects.filter(patient=patient)
                  .select_related('doctor__specialty', 'patient'))
        page = self.paginate_queryset(visits)
        serializer = AppointmentSerializer(page, many=True, context={'request': request})
        return self.get_paginated_response(serializer.data)
