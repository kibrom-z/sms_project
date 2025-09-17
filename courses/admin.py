from django.contrib import admin
from .models import Course, Enrollment, Grade, CourseMaterial, StudentSubmission

@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ("code", "title", "teacher", "created_at")
    search_fields = ("code", "title", "teacher__user__username")
    list_filter = ("created_at", "teacher")

@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ("student", "course", "enrolled_at")
    search_fields = ("student__user__username", "course__code")
    list_filter = ("enrolled_at", "course")

@admin.register(Grade)
class GradeAdmin(admin.ModelAdmin):
    list_display = ("enrollment", "score", "letter", "recorded_by", "recorded_at")
    search_fields = ("enrollment__student__user__username", "enrollment__course__code")
    list_filter = ("recorded_at", "recorded_by")

@admin.register(CourseMaterial)
class CourseMaterialAdmin(admin.ModelAdmin):
    list_display = ("title", "course", "uploaded_by", "uploaded_at")
    search_fields = ("title", "course__code", "uploaded_by__user__username")
    list_filter = ("uploaded_at", "course", "uploaded_by")

@admin.register(StudentSubmission)
class StudentSubmissionAdmin(admin.ModelAdmin):
    list_display = ("course", "student", "submitted_at")
    search_fields = ("course__code", "student__user__username")
    list_filter = ("submitted_at", "course")
