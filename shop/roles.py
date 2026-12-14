from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType

from .models import Profile


ROLE_PERMISSIONS = {
    Profile.Role.VENDOR: [
        "add_store", "change_store", "delete_store", "view_store",
        "add_product", "change_product", "delete_product", "view_product",
    ],
    Profile.Role.BUYER: [
        "view_store", "view_product", "add_order", "view_order",
        "add_review", "view_review",
    ],
}


def assign_role_group(user, role):
    """Assign a user to the group and permissions for their shop role."""
    group, _ = Group.objects.get_or_create(name=role.title())
    content_types = ContentType.objects.filter(app_label="shop")
    permissions = Permission.objects.filter(
        content_type__in=content_types,
        codename__in=ROLE_PERMISSIONS[role],
    )
    group.permissions.set(permissions)
    user.groups.add(group)
