from django.contrib import admin
from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import TeacherProfile, StudentProfile


class TeacherProfileAdminForm(forms.ModelForm):
    class Meta:
        model = TeacherProfile
        fields = "__all__"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Only allow selecting users that don't already have a teacher profile
        self.fields["user"].queryset = User.objects.filter(teacher_profile__isnull=True)


@admin.register(TeacherProfile)
class TeacherProfileAdmin(admin.ModelAdmin):
    form = TeacherProfileAdminForm
    list_display = ("user",)
    search_fields = ("user__username", "user__email")
    autocomplete_fields = ("user",)


@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "sex", "batch")
    search_fields = ("user__username", "user__email", "batch")
    autocomplete_fields = ("user",)


class UserAdmin(BaseUserAdmin):
    actions = ["make_teachers"]

    def make_teachers(self, request, queryset):
        created_count = 0
        for user in queryset:
            _, created = TeacherProfile.objects.get_or_create(user=user)
            if created:
                created_count += 1
        self.message_user(request, f"Teacher profiles created for {created_count} user(s).")
    make_teachers.short_description = "Create TeacherProfile for selected users"


# Re-register User with the custom admin to expose the bulk action
admin.site.unregister(User)
admin.site.register(User, UserAdmin)

# Register your models here.
