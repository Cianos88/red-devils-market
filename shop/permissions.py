"""Role-based permissions for the shop API."""

from rest_framework.permissions import BasePermission

from .models import Profile


class IsVendor(BasePermission):
    """Allow access only to signed-in vendor accounts."""

    def has_permission(self, request, view):
        """Check that the current user has a vendor profile."""
        user = request.user
        return (
            user.is_authenticated
            and hasattr(user, "profile")
            and user.profile.role == Profile.Role.VENDOR
        )


class IsShopUser(BasePermission):
    """Allow access only to signed-in buyer or vendor accounts."""

    def has_permission(self, request, view):
        """Check that the current user has a supported shop role."""
        user = request.user
        return (
            user.is_authenticated
            and hasattr(user, "profile")
            and user.profile.role in {Profile.Role.BUYER, Profile.Role.VENDOR}
        )
