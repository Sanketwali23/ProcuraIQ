from django import template
from procurement.permissions import ROLE_ACCESS, user_has_any_role

register = template.Library()


@register.filter
def get_user_role(user):
    if not user.is_authenticated:
        return "Guest"

    if user.is_superuser:
        return "Administrator"

    role = user.groups.first()
    return role.name if role else "Unassigned"


@register.filter
def has_group(user, group_name):
    if not user.is_authenticated:
        return False

    if user.is_superuser:
        return True

    return user.groups.filter(name=group_name).exists()


@register.simple_tag
def can_access(user, capability):
    return user_has_any_role(user, ROLE_ACCESS.get(capability, ()))
