from django.core.exceptions import PermissionDenied


def has_role(user, name):
    return user.is_superuser or user.groups.filter(name=name).exists()


def require_role(user, *names):
    if not (user.is_superuser or user.groups.filter(name__in=names).exists()):
        raise PermissionDenied
