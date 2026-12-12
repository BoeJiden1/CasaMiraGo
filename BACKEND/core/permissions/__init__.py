
from rest_framework.permissions import BasePermission
class IsSuperAdmin(BasePermission):

    message = "Only Superadmin accounts can access this resource."

    def has_permission(self, request, view):

        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.is_superuser
        )
