from django.apps import apps
from django.shortcuts import render
from django.urls import reverse


def _has_admin_permissions(user) -> bool:
    """Indica si la cuenta tiene acceso efectivo a algún modelo del Admin."""
    if user.is_superuser:
        return True
    return any(user.has_module_perms(app_config.label) for app_config in apps.get_app_configs())


class AdminStaffAccessMiddleware:
    """
    Muestra una página 403 personalizada a usuarios autenticados que intentan
    entrar al Django Admin sin `is_staff` o sin permisos efectivos de Django.

    Se excluyen las rutas de login y logout del admin para que la persona pueda
    cambiar de cuenta o cerrar su sesión sin quedar bloqueada.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        user = request.user
        if user.is_authenticated:
            admin_prefix = reverse("admin:index")
            exempt_paths = {reverse("admin:login"), reverse("admin:logout")}
            if (
                request.path.startswith(admin_prefix)
                and request.path not in exempt_paths
                and (not user.is_staff or not _has_admin_permissions(user))
            ):
                return render(request, "admin_403.html", status=403)
        return self.get_response(request)
