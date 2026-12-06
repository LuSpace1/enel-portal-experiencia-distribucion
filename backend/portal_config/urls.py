from django.conf import settings
from django.contrib import admin
from django.http import HttpResponse, JsonResponse
from django.urls import include, path, re_path

from apps.authentication.views import ThrottledTokenView


def healthz(_request):
    return JsonResponse({"status": "ok", "service": "enel-portal-experiencia-distribucion"})


def spa_index(_request, *_args, **_kwargs):
    index_path = settings.FRONTEND_DIST_DIR / "index.html"
    if index_path.exists():
        return HttpResponse(index_path.read_text(encoding="utf-8"), content_type="text/html; charset=utf-8")
    return HttpResponse(
        "Frontend compilado no encontrado. Ejecuta 'npm run build' en frontend/.",
        status=503,
        content_type="text/plain; charset=utf-8",
    )


urlpatterns = [
    path("healthz/", healthz, name="healthz"),
    path("django-admin/", admin.site.urls),
    path("api/auth/", include("apps.authentication.urls")),
    path("api/scim/v2/", include("apps.authentication.scim_urls")),
    # Token OAuth2 client_credentials con limite de peticiones por cliente/IP.
    path("o/token/", ThrottledTokenView.as_view(), name="oauth2_token"),
    path("o/", include("oauth2_provider.urls", namespace="oauth2_provider")),
    # Alias en la ruta que suele documentar la integracion.
    path("token/", ThrottledTokenView.as_view(), name="oauth2_token_alias"),
    path("api/cms/", include("apps.cms.urls")),
    path("api/analytics/", include("apps.analytics.urls")),
    re_path(
        r"^(?!healthz/|django-admin/|api/|o/|token/|static/|media/|assets/).*$",
        spa_index,
        name="spa_fallback",
    ),
]
