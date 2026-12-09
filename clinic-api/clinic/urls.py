import os

from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from appointments.urls import router as appointments_router
from content.urls import router as content_router
from doctors.urls import router as doctors_router
from users.urls import router as users_router

router = DefaultRouter()
for app_router in (users_router, doctors_router, appointments_router, content_router):
    router.registry.extend(app_router.registry)

admin.site.site_header = 'Клиника — администрирование'
admin.site.site_title = 'Клиника'
admin.site.index_title = 'Управление клиникой'

urlpatterns = [
    path(f"{os.getenv('ADMIN_URL', 'admin')}/", admin.site.urls),
    path('api/v1/', include('users.urls')),
    path('api/v1/', include(router.urls)),
    path('api-auth/', include('rest_framework.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
