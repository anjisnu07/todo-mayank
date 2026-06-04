from rest_framework.permissions import BasePermission

from .models import User


class IsAdminOrSuperuser(BasePermission):
    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.is_admin_or_superuser
        )


class IsSuperuser(BasePermission):
    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.role == User.Role.SUPERUSER
        )


class IsOwnerOrAdminOrSuperuser(BasePermission):
    def has_object_permission(self, request, view, obj):
        if request.user.is_admin_or_superuser:
            return True
        return obj == request.user
