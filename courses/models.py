from django.db import models
from django.contrib.auth.models import User
from users.models import StudentProfile, TeacherProfile

class Course(models.Model):
    title = models.CharField(max_length=200)
    code = models.CharField(max_length=20, unique=True)
    description = models.TextField(blank=True)
    teacher = models.ForeignKey(TeacherProfile, on_delete=models.SET_NULL, null=True, related_name="courses")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self) -> str:
        return f"{self.code} - {self.title}"

class Enrollment(models.Model):
    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name="enrollments")
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="enrollments")
    enrolled_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("student", "course")

    def __str__(self) -> str:
        return f"{self.student.user.username} -> {self.course.code}"

class Grade(models.Model):
    enrollment = models.ForeignKey(Enrollment, on_delete=models.CASCADE, related_name="grades")
    score = models.DecimalField(max_digits=5, decimal_places=2)
    letter = models.CharField(max_length=2, blank=True)
    recorded_by = models.ForeignKey(TeacherProfile, on_delete=models.SET_NULL, null=True, related_name="recorded_grades")
    recorded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return f"{self.enrollment.student.user.username} {self.enrollment.course.code} = {self.score}"

class CourseMaterial(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="materials")
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    file = models.FileField(upload_to='course_materials/')
    uploaded_by = models.ForeignKey(TeacherProfile, on_delete=models.CASCADE, related_name="uploaded_materials")
    uploaded_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self) -> str:
        return f"{self.course.code} - {self.title}"

class StudentSubmission(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="submissions")
    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name="submissions")
    message = models.TextField(blank=True)
    file = models.FileField(upload_to='student_submissions/', blank=True, null=True)
    submitted_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return f"{self.student.user.username} -> {self.course.code} ({self.submitted_at:%Y-%m-%d})"

class Message(models.Model):
    SENDER_CHOICES = (
        ("teacher", "Teacher"),
        ("student", "Student"),
    )
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="messages")
    teacher = models.ForeignKey(TeacherProfile, on_delete=models.CASCADE, related_name="messages")
    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name="messages")
    sender = models.CharField(max_length=10, choices=SENDER_CHOICES)
    text = models.TextField(blank=True)
    file = models.FileField(upload_to='messages/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]

    def __str__(self) -> str:
        return f"{self.course.code} {self.teacher.user.username}<->{self.student.user.username} ({self.sender})"