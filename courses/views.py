from django.shortcuts import render


def course_list(request):
    return render(request, "courses/course_list.html")


def teacher_courses(request):
    return render(request, "courses/teacher_courses.html")
