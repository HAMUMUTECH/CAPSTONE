from django.contrib.auth.signals import user_logged_in, user_logged_out
from django.dispatch import receiver
from apps.core.utils import log_system_activity

@receiver(user_logged_in)
def log_user_login(sender, request, user, **kwargs):
    log_system_activity(user, 'login', request)

@receiver(user_logged_out)
def log_user_logout(sender, request, user, **kwargs):
    log_system_activity(user, 'logout', request)
