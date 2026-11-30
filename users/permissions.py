from rest_framework.permissions import BasePermission


class IsModer(BasePermission):
    """Проверяет, состоит ли пользователь в группе «moderators»."""

    message = "Недостаточно прав: доступно только модераторам."

    def has_permission(self, request, view):
        return request.user.groups.filter(name="moderators").exists()


class IsOwner(BasePermission):
    """Разрешает доступ к объекту только его владельцу."""

    message = "Недостаточно прав: вы не являетесь владельцем этого объекта."

    def has_object_permission(self, request, view, obj):
        return obj.owner == request.user