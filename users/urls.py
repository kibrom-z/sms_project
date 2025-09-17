# users/urls.py
from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path("", views.home, name="home"),  # Home page
    path("signup/student/", views.student_signup, name="student_signup"),
    path("signup/teacher/", views.teacher_signup, name="teacher_signup"),
    path("login/", auth_views.LoginView.as_view(template_name="users/login.html"), name="login"),
    path("logout/", views.logout_view, name="logout"),

    # Dashboards
    path("dashboard/student/", views.student_dashboard, name="student_dashboard"),
    path("dashboard/teacher/", views.teacher_dashboard, name="teacher_dashboard"),

    # Redirect chooser
    path("redirect-dashboard/", views.redirect_dashboard, name="redirect_dashboard"),

    # Teacher features
    path("teacher/courses/manage/", views.teacher_manage_courses, name="teacher_manage_courses"),
    path("teacher/courses/assigned/", views.teacher_assigned_courses, name="teacher_assigned_courses"),
    path("teacher/courses/students/", views.teacher_course_students, name="teacher_course_students"),
    path("teacher/materials/upload/", views.teacher_upload_materials, name="teacher_upload_materials"),
    path("teacher/assignments/", views.teacher_assignments, name="teacher_assignments"),
    path("teacher/assignments/<int:course_id>/student/<int:student_id>/", views.teacher_message_student, name="teacher_message_student"),
    path("teacher/profile/", views.teacher_profile, name="teacher_profile"),
    path("teacher/profile/update/", views.teacher_profile_update, name="teacher_profile_update"),
    path("teacher/profile/password/", auth_views.PasswordChangeView.as_view(template_name="users/teacher_change_password.html", success_url="/teacher/profile/"), name="teacher_change_password"),
    path("teacher/attendance/", views.teacher_attendance, name="teacher_attendance"),
    path("teacher/grades/", views.teacher_grades, name="teacher_grades"),
    path("teacher/grades/<int:course_id>/student/<int:student_id>/", views.teacher_grade_student, name="teacher_grade_student"),
    path("teacher/announcements/", views.teacher_announcements, name="teacher_announcements"),

    # Student course browsing
    path("student/courses/", views.student_browse_courses, name="student_browse_courses"),
    path("student/courses/<int:course_id>/materials/", views.student_course_materials, name="student_course_materials"),
    
    # Student profile management
    path("student/profile/", views.student_profile, name="student_profile"),
    path("student/profile/update/", views.student_profile_update, name="student_profile_update"),
    path("student/profile/password/", auth_views.PasswordChangeView.as_view(template_name="users/student_change_password.html", success_url="/student/profile/"), name="student_change_password"),
]



