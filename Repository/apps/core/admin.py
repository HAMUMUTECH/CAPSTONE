# apps/core/admin.py
from django.contrib import admin
from django.utils import timezone
from .utils import auto_archive_old_logs
from .models import SystemActivityLog, ArchivedSystemActivityLog, RecentActivity


admin.site.site_header = "PSAU Thesis Hub Administration"
admin.site.site_title = "PSAU Thesis Hub Admin"
admin.site.index_title = "Welcome to the PSAU Repository Dashboard"


@admin.register(SystemActivityLog)
class SystemActivityLogAdmin(admin.ModelAdmin):
    list_display = ('user', 'action', 'timestamp', 'ip_address')
    list_filter = ('action', 'timestamp')
    search_fields = ('user__username', 'action')


@admin.register(ArchivedSystemActivityLog)
class ArchivedSystemActivityLogAdmin(admin.ModelAdmin):
    list_display = ('user', 'action', 'timestamp', 'archived_at')
    list_filter = ('action', 'archived_at')
    search_fields = ('user__username', 'action')


def admin_dashboard(request):
    if request.user.is_staff:  # only-admin users
        auto_archive_old_logs()
    
