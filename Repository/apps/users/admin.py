from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import Role, User
from apps.thesis.models import Program, Major  # ✅ Import these (adjust if path differs)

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
                "program",      # ✅ Added
                "major",        # ✅ Added
                "profile_photo" # Optional, include if you want it editable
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
                "profile_photo"
            ),
        }),
    )

    list_display = (
        "username", "email", "role",
        "first_name", "middle_name", "last_name",
        "student_id", "program", "major",  # ✅ Added
        "is_approved", "is_staff"
    )

    list_filter = ("role", "is_approved", "program", "major")  # ✅ Added

    search_fields = (
        "username", "email", "first_name", "last_name", "student_id"
    )
