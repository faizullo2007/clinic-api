from django.urls import path
from rest_framework.routers import SimpleRouter
from rest_framework_simplejwt.views import TokenRefreshView

from .views import AuthViewSet, LoginView, PatientViewSet

router = SimpleRouter()
router.register('auth', AuthViewSet, basename='auth')
router.register('patients', PatientViewSet, basename='patient')

urlpatterns = [
    path('auth/login/', LoginView.as_view(), name='login'),
    path('auth/refresh/', TokenRefreshView.as_view(), name='token-refresh'),
]
