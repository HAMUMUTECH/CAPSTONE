from django.db import models
from django.contrib.auth.models import AbstractUser
from apps.thesis.models import Program, Major  



class Role(models.Model):
    name = models.CharField(max_length=50, unique=True)  # Student, Admin

    def __str__(self):
        return self.name


class User(AbstractUser):
    role = models.ForeignKey(Role, on_delete=models.SET_NULL, null=True)
    first_name = models.CharField(max_length=255)
    middle_name = models.CharField(max_length=255, blank=True)
    last_name = models.CharField(max_length=255)
    student_id = models.CharField(max_length=20, unique=True, blank=True)
    is_approved = models.BooleanField(default=False)
    profile_photo = models.ImageField(
        upload_to='profile_photos/',
        default='profile_photos/default.png',
        blank=True,
        null=True
    )

    # ✅ NEW FIELDS
    program = models.ForeignKey(
        Program, on_delete=models.SET_NULL, null=True, blank=True,
        related_name="students"
    )
    major = models.ForeignKey(
        Major, on_delete=models.SET_NULL, null=True, blank=True,
        related_name="students"
    )

    def __str__(self):
        return f"{self.username} ({self.program.name if self.program else 'No Program'})"

    def is_student(self):
        return self.role and self.role.name.lower() == "student"

    def is_office_staff(self):
        return self.role and self.role.name.lower() == "admin"
