from django.conf import settings
from django.db import models
from apps.thesis.models import Thesis  

class RecentActivity(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="recent_activities"
    )
    thesis = models.ForeignKey(
        Thesis,
        on_delete=models.CASCADE,
        related_name="recent_activities"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.user.username} viewed {self.thesis.title}"