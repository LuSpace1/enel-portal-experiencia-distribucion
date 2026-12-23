from django.shortcuts import render
from django.urls import reverse


class AdminStaffAccessMiddleware:
    """
    Muestra una página 403 personalizada a usuarios autenticados que intentan
    entrar al Django Admin sin `is_staff`.

    Se excluyen las rutas de login y logout del admin para que la persona pueda
    cambiar de cuenta o cerrar su sesión sin quedar bloqueada.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        user = request.user
        if user.is_authenticated and not user.is_staff:
            admin_prefix = reverse("admin:index")
            exempt_paths = {reverse("admin:login"), reverse("admin:logout")}
            if request.path.startswith(admin_prefix) and request.path not in exempt_paths:
                return render(request, "admin_403.html", status=403)
        return self.get_response(request)
