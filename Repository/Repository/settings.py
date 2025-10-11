"""
Django settings for Repository project.
"""

from pathlib import Path
import os



## SMTP
EMAIL_BACKEND = os.environ.get("DJANGO_EMAIL_BACKEND", "django.core.mail.backends.smtp.EmailBackend")
EMAIL_HOST = os.environ.get("EMAIL_HOST", "smtp.gmail.com")
EMAIL_PORT = int(os.environ.get("EMAIL_PORT", 587))


EMAIL_HOST_USER = "emaristela2214@iskwela.psau.edu.ph"
EMAIL_HOST_PASSWORD = "ezylpqznfcijeadz"

EMAIL_USE_TLS = True
DEFAULT_FROM_EMAIL = EMAIL_HOST_USER

# IMAP
IMAP_HOST = os.environ.get("IMAP_HOST", "imap.gmail.com")
IMAP_PORT = int(os.environ.get("IMAP_PORT", 993))
INBOX_EMAIL_ACCOUNT = EMAIL_HOST_USER
INBOX_EMAIL_PASSWORD = EMAIL_HOST_PASSWORD
SITE_BASE_URL = "https://psaugsrepository.com"





# Points to: CAPSTONE/Repository/
BASE_DIR = Path(__file__).resolve().parent.parent

# Points to: CAPSTONE/
PROJECT_ROOT = BASE_DIR.parent


SECRET_KEY = 'django-insecure-ku54vn!s-n!bcdd7+*qgp96(%)mf9x#&l9vs+re32ph-2$63#v'
DEBUG = True #hosting true - false
ALLOWED_HOSTS = ['psaugsrepository.com','www.psaugsrepository.com','72.60.211.220']



INSTALLED_APPS = [
    # Local apps
    'apps.api',
    'apps.archive',
    'apps.core',
    'apps.dashboard',
    'apps.thesis',
    'apps.users',
    "widget_tweaks",    
    "apps.messaging",


    # Django built-in apps
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',

]
AUTH_USER_MODEL = 'users.User'



# MIDDLEWARE
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]


# URL / WSGI CONFIGURATION
LOGIN_REDIRECT_URL = "home"  
LOGOUT_REDIRECT_URL = "landing" 


ROOT_URLCONF = 'Repository.urls'
WSGI_APPLICATION = 'Repository.wsgi.application'


# TEMPLATES
TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [
            BASE_DIR / 'templates',  # CAPSTONE/Repository/templates/
        ],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]



# DATABASE
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'repository',
        'USER': 'root',
        'PASSWORD': 'StrongPassword123!',
        'PORT': '3306',
        'HOST': 'localhost'
    }
}




# PASSWORD VALIDATION
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]



# LOCALIZATION
LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'Asia/Manila'
USE_I18N = True
USE_TZ = True




# STATIC & MEDIA FILES
STATIC_URL = '/static/'
STATICFILES_DIRS = [
    BASE_DIR / 'static',  # CAPSTONE/Repository/static/
]
STATIC_ROOT = PROJECT_ROOT / 'staticfiles'  # CAPSTONE/staticfiles/

MEDIA_URL = '/media/'
MEDIA_ROOT = PROJECT_ROOT / 'media'  # CAPSTONE/media/



# DEFAULT PRIMARY KEY TYPE
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'
