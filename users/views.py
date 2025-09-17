#from django.shortcuts import render

# Create your views here.
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout as auth_logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.db.models import Count
from django.views.decorators.http import require_http_methods
from django.http import JsonResponse, Http404
from .forms import StudentSignUpForm, TeacherSignUpForm, CourseMaterialForm, TeacherDetailsUpdateForm, StudentSubmissionForm, MessageForm
from .models import StudentProfile, TeacherProfile
from courses.models import Course, CourseMaterial, Enrollment, StudentSubmission, Message, Grade
from django.urls import reverse
from django.db import IntegrityError


def home(request):
    """Home page view"""
    return render(request, 'users/home.html')


def signup(request):
    if request.method == "POST":
        form = StudentSignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("home")
    else:
        form = StudentSignUpForm()
    return render(request, "users/signup.html", {"form": form})


def student_signup(request):
    if request.method == "POST":
        form = StudentSignUpForm(request.POST)
        if form.is_valid():
            # Prevent duplicate usernames gracefully
            desired_username = form.cleaned_data.get("username")
            if User.objects.filter(username=desired_username).exists():
                form.add_error("username", "This username is already taken.")
                return render(request, "users/signup.html", {"form": form})
            try:
                user = form.save()
            except IntegrityError:
                form.add_error("username", "This username is already taken.")
                return render(request, "users/signup.html", {"form": form})
            login(request, user)
            # After signup, redirect to dashboard chooser
            return redirect("redirect_dashboard")
    else:
        form = StudentSignUpForm()
    return render(request, "users/signup.html", {"form": form})


def teacher_signup(request):
    if request.method == "POST":
        form = TeacherSignUpForm(request.POST)
        if form.is_valid():
            # Prevent duplicate usernames gracefully
            desired_username = form.cleaned_data.get("username")
            if User.objects.filter(username=desired_username).exists():
                form.add_error("username", "This username is already taken.")
                return render(request, "users/signup.html", {"form": form})
            try:
                user = form.save()
            except IntegrityError:
                form.add_error("username", "This username is already taken.")
                return render(request, "users/signup.html", {"form": form})
            login(request, user)
            return redirect("redirect_dashboard")
    else:
        form = TeacherSignUpForm()
    return render(request, "users/signup.html", {"form": form})

@login_required
def student_dashboard(request):
    return render(request, "users/student_dashboard.html")


@login_required
def redirect_dashboard(request):
    # Route based on profile type
    user = request.user
    if hasattr(user, "student_profile"):
        return redirect("student_dashboard")
    if hasattr(user, "teacher_profile"):
        try:
            return redirect(reverse("teacher_dashboard"))
        except Exception:
            pass
    try:
        return redirect(reverse("course_list"))
    except Exception:
        return redirect("/")


@login_required
def teacher_dashboard(request):
    return render(request, 'users/teacher_dashboard.html')


@login_required
def admin_dashboard(request):
    return render(request, 'users/admin_dashboard.html')


# --- Student feature placeholders ---

@login_required
def student_profile(request):
    student_profile = getattr(request.user, 'student_profile', None)
    if not student_profile:
        messages.error(request, "Only students can access this page.")
        return redirect('home')
    
    return render(request, 'users/student_profile.html', {
        'student_profile': student_profile
    })


@login_required
def student_profile_update(request):
    student_profile = getattr(request.user, 'student_profile', None)
    if not student_profile:
        messages.error(request, "Only students can access this page.")
        return redirect('home')
    
    if request.method == 'POST':
        # Update user information
        user = request.user
        user.first_name = request.POST.get('first_name', user.first_name)
        user.last_name = request.POST.get('last_name', user.last_name)
        user.email = request.POST.get('email', user.email)
        user.save()
        
        # Update student profile information
        student_profile.student_id = request.POST.get('student_id', student_profile.student_id)
        student_profile.department = request.POST.get('department', student_profile.department)
        student_profile.year = request.POST.get('year', student_profile.year)
        student_profile.phone = request.POST.get('phone', student_profile.phone)
        student_profile.address = request.POST.get('address', student_profile.address)
        student_profile.save()
        
        messages.success(request, "Profile updated successfully!")
        return redirect('student_profile')
    
    return render(request, 'users/student_profile_update.html', {
        'student_profile': student_profile
    })


@login_required
def student_courses(request):
    return render(request, 'users/placeholder.html', {
        'title': 'My Courses',
        'description': 'Enroll in and view your courses.'
    })


@login_required
def student_grades(request):
    return render(request, 'users/placeholder.html', {
        'title': 'My Grades',
        'description': 'View your grades across enrolled courses.'
    })


@login_required
def student_attendance(request):
    return render(request, 'users/placeholder.html', {
        'title': 'Attendance',
        'description': 'View your attendance records.'
    })


@login_required
def student_assignments(request):
    return render(request, 'users/placeholder.html', {
        'title': 'Assignments',
        'description': 'View and submit assignments.'
    })


@login_required
def student_announcements(request):
    return render(request, 'users/placeholder.html', {
        'title': 'Announcements',
        'description': 'Read announcements from teachers and admins.'
    })


# --- Teacher feature placeholders ---

@login_required
def teacher_manage_courses(request):
    return render(request, 'users/placeholder.html', {
        'title': 'Manage Courses',
        'description': 'Create and manage courses you teach.'
    })


@login_required
def teacher_assignments(request):
    teacher_profile = getattr(request.user, 'teacher_profile', None)
    if not teacher_profile:
        messages.error(request, "Only teachers can access this page.")
        return redirect('home')

    # Gather submissions grouped by course and student
    courses = Course.objects.filter(teacher=teacher_profile).order_by('code')
    course_data = []
    for course in courses:
        subs = (
            StudentSubmission.objects
            .filter(course=course)
            .select_related('student__user')
            .order_by('-submitted_at')
        )
        course_data.append({
            'course': course,
            'submissions': subs,
        })
    return render(request, 'users/teacher_assignments.html', {
        'course_data': course_data,
    })

@login_required
def teacher_message_student(request, course_id: int, student_id: int):
    teacher_profile = getattr(request.user, 'teacher_profile', None)
    if not teacher_profile:
        messages.error(request, "Only teachers can access this page.")
        return redirect('home')

    course = get_object_or_404(Course, id=course_id, teacher=teacher_profile)
    student = get_object_or_404(StudentProfile, id=student_id)
    # ensure student is enrolled
    if not Enrollment.objects.filter(course=course, student=student).exists():
        raise Http404("Student not enrolled in this course.")

    if request.method == 'POST':
        form = MessageForm(request.POST, request.FILES)
        if form.is_valid():
            Message.objects.create(
                course=course,
                teacher=teacher_profile,
                student=student,
                sender='teacher',
                text=form.cleaned_data.get('text', ''),
                file=form.cleaned_data.get('file'),
            )
            messages.success(request, 'Message sent.')
            return redirect('teacher_message_student', course_id=course.id, student_id=student.id)
    else:
        form = MessageForm()

    thread = Message.objects.filter(course=course, teacher=teacher_profile, student=student)

    return render(request, 'users/teacher_message_student.html', {
        'course': course,
        'student': student,
        'form': form,
        'thread': thread,
    })


@login_required
def teacher_attendance(request):
    return render(request, 'users/placeholder.html', {
        'title': 'Attendance',
        'description': 'Mark and update student attendance.'
    })


@login_required
def teacher_grades(request):
    teacher_profile = getattr(request.user, 'teacher_profile', None)
    if not teacher_profile:
        messages.error(request, "Only teachers can access this page.")
        return redirect('home')

    # Get all courses taught by this teacher
    courses = Course.objects.filter(teacher=teacher_profile).order_by('code')
    
    # Get course data with enrolled students and their grades
    course_data = []
    for course in courses:
        enrollments = course.enrollments.select_related('student__user').prefetch_related('grades').all()
        students_data = []
        
        for enrollment in enrollments:
            # Get the latest grade for this enrollment
            latest_grade = enrollment.grades.order_by('-recorded_at').first()
            students_data.append({
                'enrollment': enrollment,
                'student': enrollment.student,
                'latest_grade': latest_grade,
                'has_grade': latest_grade is not None
            })
        
        course_data.append({
            'course': course,
            'students': students_data
        })
    
    return render(request, 'users/teacher_grades.html', {
        'course_data': course_data
    })


@login_required
def teacher_grade_student(request, course_id: int, student_id: int):
    teacher_profile = getattr(request.user, 'teacher_profile', None)
    if not teacher_profile:
        messages.error(request, "Only teachers can access this page.")
        return redirect('home')

    course = get_object_or_404(Course, id=course_id, teacher=teacher_profile)
    student = get_object_or_404(StudentProfile, id=student_id)
    
    # Ensure student is enrolled in this course
    enrollment = get_object_or_404(Enrollment, course=course, student=student)
    
    if request.method == 'POST':
        from courses.forms import GradeForm
        form = GradeForm(request.POST)
        if form.is_valid():
            # Create or update the grade
            grade, created = Grade.objects.update_or_create(
                enrollment=enrollment,
                defaults={
                    'score': form.cleaned_data['score'],
                    'letter': form.cleaned_data['letter'],
                    'recorded_by': teacher_profile
                }
            )
            
            if created:
                messages.success(request, f'Grade recorded for {student.user.get_full_name()}.')
            else:
                messages.success(request, f'Grade updated for {student.user.get_full_name()}.')
            
            return redirect('teacher_grades')
    else:
        from courses.forms import GradeForm
        # Pre-populate form with existing grade if available
        latest_grade = enrollment.grades.order_by('-recorded_at').first()
        initial_data = {}
        if latest_grade:
            initial_data = {
                'score': latest_grade.score,
                'letter': latest_grade.letter
            }
        form = GradeForm(initial=initial_data)

    return render(request, 'users/teacher_grade_student.html', {
        'course': course,
        'student': student,
        'enrollment': enrollment,
        'form': form,
        'latest_grade': enrollment.grades.order_by('-recorded_at').first()
    })


@login_required
def teacher_announcements(request):
    return render(request, 'users/placeholder.html', {
        'title': 'Announcements',
        'description': 'Post announcements to your classes.'
    })


# --- Additional Teacher placeholders per requirements ---

@login_required
def teacher_assigned_courses(request):
    teacher_profile = getattr(request.user, 'teacher_profile', None)
    courses = (
        Course.objects.filter(teacher=teacher_profile).annotate(enrolled_count=Count('enrollments'))
        if teacher_profile else []
    )
    return render(request, 'users/teacher_assigned_courses.html', {
        'courses': courses,
    })


@login_required
def teacher_upload_materials(request):
    teacher_profile = getattr(request.user, 'teacher_profile', None)
    
    if not teacher_profile:
        messages.error(request, "You don't have permission to access this page.")
        return redirect('home')
    
    if request.method == 'POST':
        form = CourseMaterialForm(request.POST, request.FILES)
        if form.is_valid():
            material = form.save(commit=False)
            material.uploaded_by = teacher_profile
            material.save()
            messages.success(request, f"Material '{material.title}' uploaded successfully!")
            return redirect('teacher_upload_materials')
    else:
        form = CourseMaterialForm()
        # Filter courses to only show courses taught by this teacher
        form.fields['course'].queryset = Course.objects.filter(teacher=teacher_profile)
    
    # Get existing materials uploaded by this teacher
    materials = CourseMaterial.objects.filter(uploaded_by=teacher_profile).order_by('-uploaded_at')
    
    return render(request, 'users/teacher_upload_materials.html', {
        'form': form,
        'materials': materials,
        'teacher_profile': teacher_profile
    })


@login_required
def teacher_profile(request):
    teacher_profile = getattr(request.user, 'teacher_profile', None)
    if not teacher_profile:
        messages.error(request, "Only teachers can access this page.")
        return redirect('home')
    
    return render(request, 'users/teacher_profile.html', {
        'teacher_profile': teacher_profile
    })

@login_required
def teacher_profile_update(request):
    if not hasattr(request.user, 'teacher_profile'):
        messages.error(request, "Only teachers can update these details.")
        return redirect('home')

    if request.method == 'POST':
        form = TeacherDetailsUpdateForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Your profile details have been updated.')
            return redirect('teacher_profile_update')
    else:
        form = TeacherDetailsUpdateForm(instance=request.user)

    return render(request, 'users/teacher_profile_update.html', {
        'form': form,
    })


@login_required
def teacher_course_students(request):
    teacher_profile = getattr(request.user, 'teacher_profile', None)
    all_students_with_courses = []
    total_registered_students = StudentProfile.objects.count()
    
    if teacher_profile:
        # Get all courses taught by this teacher
        courses = Course.objects.filter(teacher=teacher_profile).order_by('code')
        
        # Get all unique students enrolled in any of the teacher's courses
        all_enrolled_students = set()
        for course in courses:
            for enrollment in course.enrollments.all():
                all_enrolled_students.add(enrollment.student)
        
        # For each student, get all courses they're enrolled in
        for student in sorted(all_enrolled_students, key=lambda s: (s.user.first_name, s.user.last_name)):
            student_courses = []
            for course in courses:
                if course.enrollments.filter(student=student).exists():
                    student_courses.append(f"{course.code} - {course.title}")
            
            all_students_with_courses.append({
                'student': student,
                'full_name': f"{student.user.first_name} {student.user.last_name}",
                'courses': student_courses
            })
    
    return render(request, 'users/teacher_course_students.html', {
        'all_students_with_courses': all_students_with_courses,
        'total_registered_students': total_registered_students,
    })


# --- Admin feature placeholders ---

@login_required
def admin_manage_students(request):
    return render(request, 'users/placeholder.html', {
        'title': 'Manage Students',
        'description': 'Create, update, and manage student records.'
    })


@login_required
def admin_manage_teachers(request):
    return render(request, 'users/placeholder.html', {
        'title': 'Manage Teachers',
        'description': 'Create, update, and manage teacher records.'
    })


@login_required
def admin_manage_courses(request):
    return render(request, 'users/placeholder.html', {
        'title': 'Manage Courses',
        'description': 'Create and manage course catalog.'
    })


@login_required
def admin_class_batch(request):
    return render(request, 'users/placeholder.html', {
        'title': 'Class / Batch Management',
        'description': 'Organize classes and batches.'
    })


@login_required
def admin_reports(request):
    return render(request, 'users/placeholder.html', {
        'title': 'Reports & Analytics',
        'description': 'View system-wide reports and analytics.'
    })


@login_required
def admin_settings(request):
    return render(request, 'users/placeholder.html', {
        'title': 'System Settings',
        'description': 'Configure global system preferences.'
    })


@require_http_methods(["GET"])  # allow simple GET logout to avoid CSRF issues
@login_required
def logout_view(request):
    auth_logout(request)
    next_url = request.GET.get('next')
    if next_url:
        return redirect(next_url)
    return redirect('home')

@login_required
def student_browse_courses(request):
    student_profile = getattr(request.user, 'student_profile', None)
    if not student_profile:
        messages.error(request, "Only students can access this page.")
        return redirect('home')

    enrollments = (
        Enrollment.objects
        .select_related('course', 'course__teacher', 'course__teacher__user')
        .prefetch_related('grades')
        .filter(student=student_profile)
        .order_by('course__code')
    )

    return render(request, 'users/student_browse_courses.html', {
        'enrollments': enrollments,
    })

@login_required
def student_course_materials(request, course_id: int):
    student_profile = getattr(request.user, 'student_profile', None)
    if not student_profile:
        messages.error(request, "Only students can access this page.")
        return redirect('home')

    course = get_object_or_404(Course, id=course_id)
    # Ensure the student is enrolled in this course
    if not Enrollment.objects.filter(student=student_profile, course=course).exists():
        raise Http404("You are not enrolled in this course.")

    if request.method == 'POST':
        form = StudentSubmissionForm(request.POST, request.FILES)
        if form.is_valid():
            StudentSubmission.objects.create(
                course=course,
                student=student_profile,
                message=form.cleaned_data.get('message', ''),
                file=form.cleaned_data.get('file')
            )
            messages.success(request, 'Your submission has been sent to the teacher.')
            return redirect('student_course_materials', course_id=course.id)
    else:
        form = StudentSubmissionForm()

    materials = CourseMaterial.objects.filter(course=course).order_by('-uploaded_at')
    submissions = StudentSubmission.objects.filter(course=course, student=student_profile).order_by('-submitted_at')
    thread = Message.objects.filter(course=course, student=student_profile).order_by('created_at')
    
    # Get the student's grade for this course
    enrollment = Enrollment.objects.filter(course=course, student=student_profile).first()
    grade = None
    if enrollment:
        grade = enrollment.grades.order_by('-recorded_at').first()

    return render(request, 'users/student_course_materials.html', {
        'course': course,
        'materials': materials,
        'form': form,
        'submissions': submissions,
        'thread': thread,
        'grade': grade,
    })
