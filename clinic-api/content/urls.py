from rest_framework.routers import SimpleRouter

from .views import AlbumPhotoViewSet, AnnouncementViewSet, EventViewSet, PromotionViewSet

router = SimpleRouter()
router.register('announcements', AnnouncementViewSet, basename='announcement')
router.register('events', EventViewSet, basename='event')
router.register('promotions', PromotionViewSet, basename='promotion')
router.register('album', AlbumPhotoViewSet, basename='album')

urlpatterns = []
