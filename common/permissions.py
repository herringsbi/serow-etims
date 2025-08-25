from rest_framework import permissions


class IsOpsAdmin(permissions.BasePermission):
    """
    Implement permissions to allow only Ops Admins
    """

    message = "You do not have sufficient permissions to perform this action"

    def has_permission(self, request, view):
        return request.user.is_ops_admin