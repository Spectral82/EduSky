from rest_framework.permissions import SAFE_METHODS, BasePermission


class IsModer(BasePermission):
    """Доступ только для группы moderators."""

    message = "Действие доступно только модераторам."

    def has_permission(self, request, view):
        return request.user.groups.filter(name="moderators").exists()


class IsOwner(BasePermission):
    """Доступ только владельцу объекта."""

    message = "Вы не являетесь владельцем этого объекта."

    def has_object_permission(self, request, view, obj):
        return getattr(obj, "owner", None) == request.user