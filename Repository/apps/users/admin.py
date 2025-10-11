from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.core.mail import EmailMessage
from django.conf import settings
from django.template.loader import render_to_string

from apps.core.utils import log_system_activity  # ✅ for logging
from apps.thesis.models import Program, Major
from .models import Role, User


@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    list_display = ("name",)
    search_fields = ("name",)


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    fieldsets = BaseUserAdmin.fieldsets + (
        ("Additional Info", {
            "fields": (
                "role",
                "middle_name",
                "student_id",
                "is_approved",
                "program",
                "major",
                "profile_photo",
            ),
        }),
    )

    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        (None, {
            "fields": (
                "role",
                "middle_name",
                "student_id",
                "is_approved",
                "program",
                "major",
                "profile_photo",
            ),
        }),
    )

    list_display = (
        "username", "email", "role",
        "first_name", "middle_name", "last_name",
        "student_id", "program", "major",
        "is_approved", "is_staff"
    )

    list_filter = ("role", "is_approved", "program", "major")
    search_fields = ("username", "email", "first_name", "last_name", "student_id")

    def save_model(self, request, obj, form, change):
        """
        When admin approves a pending user (is_approved changes from False → True),
        send them an approval email and log the action.
        """
        send_approval = False

        if change:  # Only check for existing user
            try:
                old_user = User.objects.get(pk=obj.pk)
                if not old_user.is_approved and obj.is_approved:
                    send_approval = True
            except User.DoesNotExist:
                pass

        super().save_model(request, obj, form, change)

        # ✅ Send approval email after saving
        if send_approval:
            subject = "Your PSAU Thesis Hub Account Has Been Approved"
            html_content = render_to_string("users/email_approved.html", {"user": obj})
            email = EmailMessage(
                subject=subject,
                body=html_content,
                from_email=settings.DEFAULT_FROM_EMAIL,
                to=[obj.email],
            )
            email.content_subtype = "html"  # Send as HTML
            try:
                email.send(fail_silently=False)
                log_system_activity(obj, "account_approved", request)
            except Exception as e:
                print(f"❌ Failed to send approval email to {obj.email}: {e}")
