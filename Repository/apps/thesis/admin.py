from django.contrib import admin
from django.utils import timezone
from .models import Program, Major, Thesis, Review



@admin.register(Program)
class ProgramAdmin(admin.ModelAdmin):
    list_display = ("name",)
    search_fields = ("name",)



@admin.register(Major)
class MajorAdmin(admin.ModelAdmin):
    list_display = ("name", "program")
    list_filter = ("program",)
    search_fields = ("name", "program__name")


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ("thesis", "reviewer", "decision", "date_reviewed")
    list_filter = ("decision", "date_reviewed")
    search_fields = ("thesis__title", "reviewer__username")



@admin.action(description="Archive selected theses")
def archive_selected(modeladmin, request, queryset):
    queryset.update(is_archived=True, archived_at=timezone.now())

@admin.action(description="Unarchive selected theses")
def unarchive_selected(modeladmin, request, queryset):
    queryset.update(is_archived=False, archived_at=None)


@admin.register(Thesis)
class ThesisAdmin(admin.ModelAdmin):
    list_display = ("title", "author", "program", "major", "year", "status", "is_archived")
    list_filter = ("status", "program", "major", "is_archived", "year")
    search_fields = ("title", "author", "abstract", "keywords")
    actions = [archive_selected, unarchive_selected]

    # Show file upload field in admin
    fieldsets = (
        (None, {
            "fields": (
                "title", "abstract", "author", "program", "major",
                "year", "keywords", "file", "status"
            )
        }),
        ("Archive Info", {
            "fields": ("is_archived", "archived_at"),
            "classes": ("collapse",)
        }),
    )
