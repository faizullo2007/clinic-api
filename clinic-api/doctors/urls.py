from rest_framework.routers import SimpleRouter

from .views import DoctorViewSet, SpecialtyViewSet

router = SimpleRouter()
router.register('specialties', SpecialtyViewSet, basename='specialty')
router.register('doctors', DoctorViewSet, basename='doctor')

urlpatterns = []
