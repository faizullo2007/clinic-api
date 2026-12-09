from rest_framework.permissions import SAFE_METHODS, BasePermission

RECEPTION_GROUP = 'Регистратура'
CONTENT_GROUP = 'Контент-менеджер'


def in_group(user, group_name):
    if not user or not user.is_authenticated:
        return False
    if user.is_superuser:
        return True
    return user.groups.filter(name=group_name).exists()


def is_reception(user):
    return in_group(user, RECEPTION_GROUP)


def is_content_manager(user):
    return in_group(user, CONTENT_GROUP)


class IsReception(BasePermission):
    message = 'Доступно только администраторам регистратуры.'

    def has_permission(self, request, view):
        return is_reception(request.user)


class IsContentManagerOrReadOnly(BasePermission):
    message = 'Редактировать могут только контент-менеджеры.'

    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return True
        return is_content_manager(request.user)


class IsOwnerOrReception(BasePermission):
    message = 'Это не ваша запись.'

    def has_object_permission(self, request, view, obj):
        return obj.patient_id == request.user.id or is_reception(request.user)
