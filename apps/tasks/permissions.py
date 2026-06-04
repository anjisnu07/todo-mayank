from rest_framework.permissions import BasePermission, SAFE_METHODS


class IsTaskOwnerOrAdminOrSuperuser(BasePermission):
    """
    Object-level: staff users can only access their own tasks.
    Admin and Superuser can access any task.
    """

    def has_object_permission(self, request, view, obj):
        if request.user.is_admin_or_superuser:
            return True
        return obj.owner == request.user
