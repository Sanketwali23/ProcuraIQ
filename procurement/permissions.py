
from functools import wraps
from typing import Callable, TypeVar, cast

from django.contrib.auth.decorators import login_required
from django.http import HttpRequest, HttpResponse, HttpResponseForbidden


ADMIN = "Administrator"

# Keep this matrix as the single source of truth for both server-side access
# checks and template navigation visibility.
ROLE_ACCESS = {
    "dashboard": (ADMIN, "Procurement Manager", "Inventory Staff", "Viewer"),
    "suppliers_read": (ADMIN, "Procurement Manager", "Viewer"),
    "suppliers_write": (ADMIN, "Procurement Manager"),
    "products_read": (ADMIN, "Procurement Manager", "Inventory Staff", "Viewer"),
    "products_write": (ADMIN, "Procurement Manager"),
    "inventory_read": (ADMIN, "Inventory Staff", "Viewer"),
    "inventory_write": (ADMIN, "Inventory Staff"),
    "orders_read": (ADMIN, "Procurement Manager", "Inventory Staff", "Viewer"),
    "orders_write": (ADMIN, "Procurement Manager"),
    "orders_receive": (ADMIN, "Inventory Staff"),
    "history_read": (ADMIN, "Procurement Manager", "Inventory Staff", "Viewer"),
    "inventory_export": (ADMIN, "Inventory Staff", "Procurement Manager", "Viewer"),
    "orders_export": (ADMIN, "Procurement Manager", "Viewer"),
    "supplier_export": (ADMIN, "Procurement Manager", "Viewer"),
    "movement_export": (ADMIN, "Inventory Staff", "Viewer"),
}


def user_has_any_role(user, allowed_roles):
    if not user.is_authenticated:
        return False
    if user.is_superuser or ADMIN in user.groups.values_list("name", flat=True):
        return True
    return bool(set(user.groups.values_list("name", flat=True)).intersection(allowed_roles))

F = TypeVar("F", bound=Callable[..., HttpResponse])


def role_required(*allowed_roles: str) -> Callable[[F], F]:
    """
    Restrict a Django view to users belonging to allowed groups.
    Superusers and Administrators have full access.
    """

    def decorator(view_func: F) -> F:

        @wraps(view_func)
        @login_required
        def wrapper(
            request: HttpRequest,
            *args: object,
            **kwargs: object
        ) -> HttpResponse:

            user = request.user

            if user.is_superuser:
                return view_func(request, *args, **kwargs)

            if user_has_any_role(user, allowed_roles):
                return view_func(request, *args, **kwargs)

            return HttpResponseForbidden(
                "403 Forbidden: You do not have permission "
                "to access this page."
            )

        return cast(F, wrapper)

    return decorator
