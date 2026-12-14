from functools import wraps

from django.core.exceptions import PermissionDenied

from .models import Profile


def role_required(role):
    """Restrict a view to signed-in users with the requested shop role."""

    def decorator(view_function):
        """Wrap a view with a role check."""

        @wraps(view_function)
        def wrapped_view(request, *args, **kwargs):
            """Check the user's profile before calling the view."""
            profile = getattr(request.user, "profile", None)
            if profile is None or profile.role != role:
                raise PermissionDenied
            return view_function(request, *args, **kwargs)

        return wrapped_view

    return decorator
