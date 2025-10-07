from django.db import models
from django.conf import settings
from django.utils import timezone


class Program(models.Model):
    name = models.CharField(max_length=100)


    def __str__(self):
        return self.name


class Major(models.Model):
    """
    New: Major belongs to a Program. Some Programs may have zero majors.
    We add this as a separate table and link Thesis.major -> Major (nullable).
    """
    program = models.ForeignKey(Program, on_delete=models.CASCADE, related_name="majors")
    name = models.CharField(max_length=150)

    def __str__(self):
        return f"{self.name} ({self.program.name})"


class Thesis(models.Model):
    """
    Extended Thesis model:
      - keep existing fields for compatibility (status, review model present)
      - add `major` (nullable) so thesis can belong to a program and optionally a major
      - add `file` to store PDF uploads
    NOTE: We keep `status` and `Review` for now so migrations don't drop columns immediately.
    Later you can remove `status` and the Review model in a separate migration after verification.
    """
    title = models.CharField(max_length=200)
    abstract = models.TextField()
    author = models.CharField(max_length=255)
    program = models.ForeignKey(Program, on_delete=models.CASCADE)
    # optional link to Major (can be NULL when program has no majors)
    major = models.ForeignKey(Major, on_delete=models.SET_NULL, null=True, blank=True)
    year = models.IntegerField()
    keywords = models.CharField(max_length=255, blank=True)

    # kept for backward compatibility; we will remove in a later step if desired
    status = models.CharField(
        max_length=50,
        choices=[
            ('pending', 'Pending'),
            ('approved', 'Approved'),
            ('rejected', 'Rejected'),
        ],
        default='pending'
    )

    # file storage for PDF (optional)
    file = models.FileField(upload_to="thesis_files/", null=True, blank=True)

    date_created = models.DateTimeField(auto_now_add=True)

    # Archive fields
    is_archived = models.BooleanField(default=False)
    archived_at = models.DateTimeField(null=True, blank=True)

    # Favorites (kept)
    favorited_by = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        related_name="favorite_theses",
        blank=True
    )

    def __str__(self):
        return self.title


# REVIEW (kept for now)
class Review(models.Model):
    thesis = models.ForeignKey(Thesis, on_delete=models.CASCADE)
    reviewer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    comments = models.TextField()
    decision = models.CharField(
        max_length=50,
        choices=[
            ('approve', 'Approve'),
            ('reject', 'Reject'),
            ('revise', 'Revise'),
        ]
    )
    date_reviewed = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.reviewer} - {self.thesis.title}"
