# apps/core/utils.py
from apps.core.models import SystemActivityLog
from datetime import timedelta
from django.utils import timezone

def log_system_activity(user, action, request=None):
    ip = request.META.get('REMOTE_ADDR') if request else None
    agent = request.META.get('HTTP_USER_AGENT', '') if request else ''
    SystemActivityLog.objects.create(
        user=user,
        action=action,
        ip_address=ip,
        user_agent=agent
    )



def auto_archive_old_logs():
    from .models import SystemActivityLog, ArchivedSystemActivityLog

    cutoff_date = timezone.now() - timedelta(days=90)
    old_logs = SystemActivityLog.objects.filter(timestamp__lt=cutoff_date)

    if old_logs.exists():
        # Move logs to archive
        archive_data = [
            ArchivedSystemActivityLog(
                user=log.user,
                action=log.action,
                timestamp=log.timestamp,
                ip_address=log.ip_address,
                user_agent=log.user_agent,
            )
            for log in old_logs
        ]
        ArchivedSystemActivityLog.objects.bulk_create(archive_data)
        old_logs.delete()
        print(f"✅ Archived {len(archive_data)} old logs.")