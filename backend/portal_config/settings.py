"""
Configuraciones de Django del portal.

Las credenciales y secretos se leen del entorno. Los valores por defecto son
solo para desarrollo local; no deben usarse en produccion.
"""

import os
from datetime import timedelta
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent

# Carga variables locales desde .env (ignorado por git); en produccion las
# variables se inyectan por el entorno.
_env_override = os.getenv("ENV_FILE", "").strip()
if _env_override:
    load_dotenv(_env_override)
elif (BASE_DIR / ".env").exists():
    load_dotenv(BASE_DIR / ".env")
elif (BASE_DIR.parent / ".env").exists():
    load_dotenv(BASE_DIR.parent / ".env")
elif (BASE_DIR.parent.parent / ".env").exists():
    load_dotenv(BASE_DIR.parent.parent / ".env")

SECRET_KEY = os.getenv("SECRET_KEY", "django-insecure-dev-only-change-me")
DEBUG = os.getenv("DEBUG", "True") == "True"
ALLOWED_HOSTS = [
    host.strip() for host in os.getenv("ALLOWED_HOSTS", "*").split(",") if host.strip()
]


INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "rest_framework",
    "rest_framework_simplejwt",
    "rest_framework_simplejwt.token_blacklist",
    "corsheaders",
    "oauth2_provider",
    "apps.authentication",
    "apps.analytics",
    "apps.cms",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "corsheaders.middleware.CorsMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "portal_config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "portal_config.wsgi.application"


# Base de datos: PostgreSQL en desarrollo, tests y produccion.
# Los valores locales viven en .env (ignorado por git). Django crea y elimina
# su propia base de test a partir de estos parametros.
_db_options = {}
_db_schema = os.getenv("DB_SCHEMA", "").strip()
if _db_schema:
    _db_options["options"] = f"-c search_path={_db_schema},public"
_db_sslmode = os.getenv("DB_SSLMODE", "").strip()
if _db_sslmode:
    _db_options["sslmode"] = _db_sslmode

DATABASES = {
    "default": {
        "ENGINE": os.getenv("DB_ENGINE", "django.db.backends.postgresql"),
        "NAME": os.getenv("DB_NAME", "dx_db"),
        "USER": os.getenv("DB_USER", "postgres"),
        "PASSWORD": os.getenv("DB_PASSWORD", "postgres"),
        "HOST": os.getenv("DB_HOST", "127.0.0.1"),
        "PORT": os.getenv("DB_PORT", "5432"),
        **({"OPTIONS": _db_options} if _db_options else {}),
    }
}


AUTH_USER_MODEL = "authentication.User"


REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": (
        "rest_framework_simplejwt.authentication.JWTAuthentication",
        "rest_framework.authentication.SessionAuthentication",
    ),
    "DEFAULT_PERMISSION_CLASSES": ("rest_framework.permissions.IsAuthenticated",),
    "DEFAULT_THROTTLE_RATES": {
        # Por visitante, no por IP: la VPN corporativa comparte la IP publica.
        "analytics": os.getenv("ANALYTICS_THROTTLE_RATE", "300/min"),
    },
}

# Dominios corporativos aceptados en la identificacion declarativa de analitica.
# Vacio = cualquiera.
PORTAL_CORREO_DOMINIOS = tuple(
    dominio.strip().lower()
    for dominio in os.getenv(
        "PORTAL_CORREO_DOMINIOS",
        os.getenv("ANALYTICS_CORREO_DOMINIOS", "enel.com,enel.cl"),
    ).split(",")
    if dominio.strip()
)


# Tokens de sesion del portal (login humano local, puente del MVP).
SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME": timedelta(hours=8),
    "REFRESH_TOKEN_LIFETIME": timedelta(days=7),
    "ROTATE_REFRESH_TOKENS": True,
    "BLACKLIST_AFTER_ROTATION": True,
    "AUTH_HEADER_TYPES": ("Bearer",),
    "USER_ID_FIELD": "id",
    "USER_ID_CLAIM": "user_id",
    # Un usuario dado de baja (active=false) pierde acceso en la siguiente peticion.
    "CHECK_USER_IS_ACTIVE": True,
}


# OAuth2 para el conector SCIM de CompAC.
OAUTH2_PROVIDER = {
    "OIDC_ENABLED": False,
    "SCOPES": {
        "scim": "Acceso SCIM para aprovisionamiento de identidades y grupos",
    },
    "DEFAULT_SCOPES": ["scim"],
    "COMPLIANT_BCP_RFC9700_IMPLICIT_GRANT": True,
    "COMPLIANT_BCP_RFC9700_PASSWORD_GRANT": True,
    "COMPLIANT_BCP_RFC9700_PKCE_METHOD": True,
    "COMPLIANT_BCP_RFC9700_ACCESS_TOKEN_TRANSPORT": True,
    "COMPLIANT_BCP_RFC9700_AUTHZ_RESPONSE_ISS": True,
    "COMPLIANT_BCP_RFC9700_TOKEN_STORAGE": True,
    "COMPLIANT_BCP_RFC9700_REDIRECT_URI_SCHEME": True,
    "ALLOWED_REDIRECT_URI_SCHEMES": ["https"],
    "REFRESH_TOKEN_REUSE_PROTECTION": True,
    "ACCESS_TOKEN_EXPIRE_SECONDS": 3600,
    "REFRESH_TOKEN_EXPIRE_SECONDS": 86400,
}


# Rol tecnico que administra el contenido de este sitio.
# Nombre propuesto: debe confirmarse con Enel/CompAC antes de produccion.
PORTAL_ADMIN_ROLE = os.getenv("PORTAL_ADMIN_ROLE", "Portal_Admin")

# Roles del CMS. Nombres propuestos en docs/CMS_FEATURE.md, pendientes de
# confirmacion con Enel/CompAC; configurables por entorno.
CMS_ADMIN_ROLE = os.getenv("CMS_ADMIN_ROLE", "CMS_Admin")

# Limites de imagenes del CMS. Con USE_S3=true los bytes se guardan en S3;
# en local se mantiene el almacenamiento del equipo.
# Almacenamiento de S3: bucket privado, prefijo por aplicacion y rol IAM.
CMS_IMAGE_MAX_BYTES = int(os.getenv("CMS_IMAGE_MAX_BYTES", str(5 * 1024 * 1024)))
CMS_IMAGE_MAX_DIMENSION = int(os.getenv("CMS_IMAGE_MAX_DIMENSION", "2560"))
CMS_IMAGE_ALLOWED_TYPES = ("image/jpeg", "image/png", "image/webp")

# Archivos multimedia. La configuracion es por entorno: local no requiere AWS
# y los entornos compartidos usan un bucket separado.
MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"
USE_S3 = os.getenv("USE_S3", "false").strip().lower() in ("1", "true", "yes")
AWS_STORAGE_BUCKET_NAME = os.getenv("AWS_STORAGE_BUCKET_NAME", "").strip()
AWS_S3_REGION_NAME = os.getenv("AWS_S3_REGION_NAME", "").strip()
AWS_S3_ENDPOINT_URL = os.getenv("AWS_S3_ENDPOINT_URL", "").strip()
AWS_S3_CUSTOM_DOMAIN = os.getenv("AWS_S3_CUSTOM_DOMAIN", "").strip()
S3_MEDIA_PREFIX = os.getenv("S3_MEDIA_PREFIX", "mvp/cms").strip("/")

if USE_S3:
    if not AWS_STORAGE_BUCKET_NAME:
        raise RuntimeError("Falta AWS_STORAGE_BUCKET_NAME con USE_S3=true")

    _s3_options = {
        "bucket_name": AWS_STORAGE_BUCKET_NAME,
        "default_acl": None,
        "file_overwrite": False,
        "querystring_auth": False,
        "object_parameters": {
            "CacheControl": "public, max-age=31536000, immutable",
        },
        "signature_version": "s3v4",
    }
    if AWS_S3_REGION_NAME:
        _s3_options["region_name"] = AWS_S3_REGION_NAME
    if AWS_S3_ENDPOINT_URL:
        _s3_options["endpoint_url"] = AWS_S3_ENDPOINT_URL
    if AWS_S3_CUSTOM_DOMAIN:
        _s3_options["custom_domain"] = AWS_S3_CUSTOM_DOMAIN

    STORAGES = {
        "default": {
            "BACKEND": "storages.backends.s3.S3Storage",
            "OPTIONS": _s3_options,
        },
        "staticfiles": {
            "BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage",
        },
    }
else:
    STORAGES = {
        "default": {
            "BACKEND": "django.core.files.storage.FileSystemStorage",
        },
        "staticfiles": {
            "BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage",
        },
    }

# Lista opcional de grupos que SCIM puede crear. Vacia = catalogo dinamico.
# El rol de administracion del portal siempre esta permitido.
SCIM_ALLOWED_GROUPS = [
    name.strip()
    for name in os.getenv("SCIM_ALLOWED_GROUPS", "").split(",")
    if name.strip()
]

# Limites de peticiones (anti fuerza bruta y anti DoS). Formato DRF: "N/minuto".
LOGIN_THROTTLE_RATE = os.getenv("LOGIN_THROTTLE_RATE", "10/min")
SCIM_THROTTLE_RATE = os.getenv("SCIM_THROTTLE_RATE", "600/min")
OAUTH_TOKEN_THROTTLE_RATE = os.getenv("OAUTH_TOKEN_THROTTLE_RATE", "30/min")


# CORS. El frontend local usa el proxy de Vite, por lo que no necesita CORS.
# En produccion define los origenes exactos; no se abre el comodin por defecto.
CORS_ALLOW_ALL_ORIGINS = (
    os.getenv("CORS_ALLOW_ALL_ORIGINS", "False").strip().lower() == "true"
)
CORS_ALLOWED_ORIGINS = [
    origin.strip()
    for origin in os.getenv("CORS_ALLOWED_ORIGINS", "").split(",")
    if origin.strip()
]


# Validacion de contrasenas (solo aplica al Admin local; CompAC no envia contrasenas).
AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.CommonPasswordValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.NumericPasswordValidator",
    },
]


LANGUAGE_CODE = "es-cl"

TIME_ZONE = "America/Santiago"

USE_I18N = True

USE_TZ = True


STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
FRONTEND_DIST_DIR = Path(os.getenv("FRONTEND_DIST_DIR", str(BASE_DIR.parent / "frontend" / "dist"))).resolve()
if FRONTEND_DIST_DIR.exists():
    WHITENOISE_ROOT = FRONTEND_DIST_DIR

SESSION_COOKIE_NAME = os.getenv("SESSION_COOKIE_NAME", "dx_sessionid")
CSRF_COOKIE_NAME = os.getenv("CSRF_COOKIE_NAME", "dx_csrftoken")
CSRF_TRUSTED_ORIGINS = [
    origin.strip()
    for origin in os.getenv("CSRF_TRUSTED_ORIGINS", "").split(",")
    if origin.strip()
]

if not DEBUG and os.getenv("HTTPS", "false").strip().lower() in ("1", "true", "yes"):
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    SECURE_SSL_REDIRECT = os.getenv("SECURE_SSL_REDIRECT", "true").strip().lower() in ("1", "true", "yes")
    SECURE_REDIRECT_EXEMPT = [r"^healthz/$"]
    SECURE_HSTS_SECONDS = int(os.getenv("SECURE_HSTS_SECONDS", "31536000"))
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
        },
    },
    "root": {
        "handlers": ["console"],
        "level": "INFO",
    },
}
