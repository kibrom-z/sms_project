from django.db import models
from django.contrib.auth.models import User

class StudentProfile(models.Model):
    SEX_CHOICES = [
        ('M', 'Male'),
        ('F', 'Female'),
        ('O', 'Other'),
    ]
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="student_profile")
    sex = models.CharField(max_length=1, choices=SEX_CHOICES, blank=True)
    batch = models.CharField(max_length=10, blank=True)

    def __str__(self):
        return f"Student: {self.user.username}"

class TeacherProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="teacher_profile")

    def __str__(self):
        return f"Teacher: {self.user.username}"

