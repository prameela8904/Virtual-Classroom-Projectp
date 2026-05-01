from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from django.utils import timezone
from accounts.models import Profile
from .models import Classroom, Material, Announcement, Assignment, Submission, Comment
from .forms import (ClassroomForm, JoinClassroomForm, MaterialForm,
                    AnnouncementForm, AssignmentForm, SubmissionForm,
                    GradeSubmissionForm, CommentForm)

def get_profile(user):
    profile, _ = Profile.objects.get_or_create(user=user)
    return profile

# ─── Dashboard ────────────────────────────────────────────────────────────────

@login_required
def dashboard(request):
    profile = get_profile(request.user)
    if profile.is_teacher():
        classrooms = Classroom.objects.filter(teacher=request.user)
        recent_submissions = Submission.objects.filter(
            assignment__classroom__teacher=request.user
        ).order_by('-submitted_at')[:5]
        context = {
            'classrooms': classrooms,
            'recent_submissions': recent_submissions,
            'profile': profile,
            'total_students': sum(c.student_count() for c in classrooms),
        }
    else:
        classrooms = request.user.enrolled_classes.filter(is_active=True)
        pending_assignments = Assignment.objects.filter(
            classroom__in=classrooms,
            status='active',
            due_date__gte=timezone.now()
        ).exclude(submissions__student=request.user).order_by('due_date')[:5]
        context = {
            'classrooms': classrooms,
            'pending_assignments': pending_assignments,
            'profile': profile,
        }
    return render(request, 'classroom/dashboard.html', context)

# ─── Classroom CRUD ───────────────────────────────────────────────────────────

@login_required
def classroom_create(request):
    profile = get_profile(request.user)
    if not profile.is_teacher():
        messages.error(request, 'Only teachers can create classrooms.')
        return redirect('dashboard')
    if request.method == 'POST':
        form = ClassroomForm(request.POST)
        if form.is_valid():
            classroom = form.save(commit=False)
            classroom.teacher = request.user
            classroom.save()
            messages.success(request, f'Classroom "{classroom.name}" created! Code: {classroom.class_code}')
            return redirect('classroom_detail', pk=classroom.pk)
    else:
        form = ClassroomForm()
    return render(request, 'classroom/classroom_form.html', {'form': form, 'title': 'Create Classroom'})

@login_required
def classroom_detail(request, pk):
    classroom = get_object_or_404(Classroom, pk=pk)
    profile = get_profile(request.user)
    is_teacher = classroom.teacher == request.user
    is_student = request.user in classroom.students.all()

    if not is_teacher and not is_student:
        messages.error(request, 'You do not have access to this classroom.')
        return redirect('dashboard')

    announcements = classroom.announcements.all()[:5]
    materials = classroom.materials.all()[:5]
    assignments = classroom.assignments.all()[:5]
    comment_form = CommentForm()

    context = {
        'classroom': classroom,
        'announcements': announcements,
        'materials': materials,
        'assignments': assignments,
        'is_teacher': is_teacher,
        'is_student': is_student,
        'profile': profile,
        'comment_form': comment_form,
    }
    return render(request, 'classroom/classroom_detail.html', context)

@login_required
def classroom_edit(request, pk):
    classroom = get_object_or_404(Classroom, pk=pk, teacher=request.user)
    if request.method == 'POST':
        form = ClassroomForm(request.POST, instance=classroom)
        if form.is_valid():
            form.save()
            messages.success(request, 'Classroom updated successfully!')
            return redirect('classroom_detail', pk=classroom.pk)
    else:
        form = ClassroomForm(instance=classroom)
    return render(request, 'classroom/classroom_form.html', {'form': form, 'title': 'Edit Classroom', 'classroom': classroom})

@login_required
def classroom_delete(request, pk):
    classroom = get_object_or_404(Classroom, pk=pk, teacher=request.user)
    if request.method == 'POST':
        name = classroom.name
        classroom.delete()
        messages.success(request, f'Classroom "{name}" deleted.')
        return redirect('dashboard')
    return render(request, 'classroom/confirm_delete.html', {'object': classroom, 'type': 'Classroom'})

@login_required
def join_classroom(request):
    profile = get_profile(request.user)
    if not profile.is_student():
        messages.error(request, 'Only students can join classrooms.')
        return redirect('dashboard')
    if request.method == 'POST':
        form = JoinClassroomForm(request.POST)
        if form.is_valid():
            code = form.cleaned_data['class_code'].upper()
            try:
                classroom = Classroom.objects.get(class_code=code, is_active=True)
                if request.user in classroom.students.all():
                    messages.warning(request, 'You are already enrolled in this classroom.')
                else:
                    classroom.students.add(request.user)
                    messages.success(request, f'Successfully joined "{classroom.name}"!')
                return redirect('classroom_detail', pk=classroom.pk)
            except Classroom.DoesNotExist:
                messages.error(request, 'Invalid class code. Please try again.')
    else:
        form = JoinClassroomForm()
    return render(request, 'classroom/join_classroom.html', {'form': form})

@login_required
def leave_classroom(request, pk):
    classroom = get_object_or_404(Classroom, pk=pk)
    if request.user in classroom.students.all():
        classroom.students.remove(request.user)
        messages.success(request, f'You have left "{classroom.name}".')
    return redirect('dashboard')

# ─── Materials CRUD ───────────────────────────────────────────────────────────

@login_required
def material_list(request, classroom_pk):
    classroom = get_object_or_404(Classroom, pk=classroom_pk)
    is_teacher = classroom.teacher == request.user
    is_student = request.user in classroom.students.all()
    if not is_teacher and not is_student:
        messages.error(request, 'Access denied.')
        return redirect('dashboard')
    materials = classroom.materials.all()
    return render(request, 'classroom/material_list.html', {
        'classroom': classroom, 'materials': materials, 'is_teacher': is_teacher
    })

@login_required
def material_create(request, classroom_pk):
    classroom = get_object_or_404(Classroom, pk=classroom_pk, teacher=request.user)
    if request.method == 'POST':
        form = MaterialForm(request.POST, request.FILES)
        if form.is_valid():
            material = form.save(commit=False)
            material.classroom = classroom
            material.created_by = request.user
            material.save()
            messages.success(request, 'Material added successfully!')
            return redirect('material_list', classroom_pk=classroom.pk)
    else:
        form = MaterialForm()
    return render(request, 'classroom/material_form.html', {
        'form': form, 'classroom': classroom, 'title': 'Add Material'
    })

@login_required
def material_edit(request, pk):
    material = get_object_or_404(Material, pk=pk, created_by=request.user)
    if request.method == 'POST':
        form = MaterialForm(request.POST, request.FILES, instance=material)
        if form.is_valid():
            form.save()
            messages.success(request, 'Material updated!')
            return redirect('material_list', classroom_pk=material.classroom.pk)
    else:
        form = MaterialForm(instance=material)
    return render(request, 'classroom/material_form.html', {
        'form': form, 'classroom': material.classroom, 'title': 'Edit Material'
    })

@login_required
def material_delete(request, pk):
    material = get_object_or_404(Material, pk=pk, created_by=request.user)
    classroom_pk = material.classroom.pk
    if request.method == 'POST':
        material.delete()
        messages.success(request, 'Material deleted.')
        return redirect('material_list', classroom_pk=classroom_pk)
    return render(request, 'classroom/confirm_delete.html', {'object': material, 'type': 'Material'})

# ─── Announcements CRUD ───────────────────────────────────────────────────────

@login_required
def announcement_list(request, classroom_pk):
    classroom = get_object_or_404(Classroom, pk=classroom_pk)
    is_teacher = classroom.teacher == request.user
    is_student = request.user in classroom.students.all()
    if not is_teacher and not is_student:
        messages.error(request, 'Access denied.')
        return redirect('dashboard')
    announcements = classroom.announcements.all()
    comment_form = CommentForm()
    return render(request, 'classroom/announcement_list.html', {
        'classroom': classroom, 'announcements': announcements,
        'is_teacher': is_teacher, 'comment_form': comment_form
    })

@login_required
def announcement_create(request, classroom_pk):
    classroom = get_object_or_404(Classroom, pk=classroom_pk, teacher=request.user)
    if request.method == 'POST':
        form = AnnouncementForm(request.POST)
        if form.is_valid():
            announcement = form.save(commit=False)
            announcement.classroom = classroom
            announcement.created_by = request.user
            announcement.save()
            messages.success(request, 'Announcement posted!')
            return redirect('announcement_list', classroom_pk=classroom.pk)
    else:
        form = AnnouncementForm()
    return render(request, 'classroom/announcement_form.html', {
        'form': form, 'classroom': classroom, 'title': 'Post Announcement'
    })

@login_required
def announcement_edit(request, pk):
    announcement = get_object_or_404(Announcement, pk=pk, created_by=request.user)
    if request.method == 'POST':
        form = AnnouncementForm(request.POST, instance=announcement)
        if form.is_valid():
            form.save()
            messages.success(request, 'Announcement updated!')
            return redirect('announcement_list', classroom_pk=announcement.classroom.pk)
    else:
        form = AnnouncementForm(instance=announcement)
    return render(request, 'classroom/announcement_form.html', {
        'form': form, 'classroom': announcement.classroom, 'title': 'Edit Announcement'
    })

@login_required
def announcement_delete(request, pk):
    announcement = get_object_or_404(Announcement, pk=pk, created_by=request.user)
    classroom_pk = announcement.classroom.pk
    if request.method == 'POST':
        announcement.delete()
        messages.success(request, 'Announcement deleted.')
        return redirect('announcement_list', classroom_pk=classroom_pk)
    return render(request, 'classroom/confirm_delete.html', {'object': announcement, 'type': 'Announcement'})

@login_required
def add_comment(request, announcement_pk):
    announcement = get_object_or_404(Announcement, pk=announcement_pk)
    if request.method == 'POST':
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.announcement = announcement
            comment.user = request.user
            comment.save()
            messages.success(request, 'Comment added!')
    return redirect('announcement_list', classroom_pk=announcement.classroom.pk)

# ─── Assignments CRUD ─────────────────────────────────────────────────────────

@login_required
def assignment_list(request, classroom_pk):
    classroom = get_object_or_404(Classroom, pk=classroom_pk)
    is_teacher = classroom.teacher == request.user
    is_student = request.user in classroom.students.all()
    if not is_teacher and not is_student:
        messages.error(request, 'Access denied.')
        return redirect('dashboard')
    assignments = classroom.assignments.all()
    submitted_ids = []
    if is_student:
        submitted_ids = list(Submission.objects.filter(
            student=request.user,
            assignment__in=assignments
        ).values_list('assignment_id', flat=True))
    return render(request, 'classroom/assignment_list.html', {
        'classroom': classroom, 'assignments': assignments,
        'is_teacher': is_teacher, 'submitted_ids': submitted_ids,
        'now': timezone.now()
    })

@login_required
def assignment_create(request, classroom_pk):
    classroom = get_object_or_404(Classroom, pk=classroom_pk, teacher=request.user)
    if request.method == 'POST':
        form = AssignmentForm(request.POST, request.FILES)
        if form.is_valid():
            assignment = form.save(commit=False)
            assignment.classroom = classroom
            assignment.created_by = request.user
            assignment.save()
            messages.success(request, 'Assignment created!')
            return redirect('assignment_list', classroom_pk=classroom.pk)
    else:
        form = AssignmentForm()
    return render(request, 'classroom/assignment_form.html', {
        'form': form, 'classroom': classroom, 'title': 'Create Assignment'
    })

@login_required
def assignment_detail(request, pk):
    assignment = get_object_or_404(Assignment, pk=pk)
    classroom = assignment.classroom
    is_teacher = classroom.teacher == request.user
    is_student = request.user in classroom.students.all()
    if not is_teacher and not is_student:
        messages.error(request, 'Access denied.')
        return redirect('dashboard')

    submission = None
    submissions = None
    form = None

    if is_student:
        try:
            submission = Submission.objects.get(assignment=assignment, student=request.user)
        except Submission.DoesNotExist:
            pass
        if not submission and request.method == 'POST':
            form = SubmissionForm(request.POST, request.FILES)
            if form.is_valid():
                sub = form.save(commit=False)
                sub.assignment = assignment
                sub.student = request.user
                sub.save()
                messages.success(request, 'Assignment submitted successfully!')
                return redirect('assignment_detail', pk=assignment.pk)
        else:
            form = SubmissionForm()

    if is_teacher:
        submissions = assignment.submissions.all().select_related('student')

    return render(request, 'classroom/assignment_detail.html', {
        'assignment': assignment, 'classroom': classroom,
        'is_teacher': is_teacher, 'is_student': is_student,
        'submission': submission, 'submissions': submissions,
        'form': form, 'now': timezone.now()
    })

@login_required
def assignment_edit(request, pk):
    assignment = get_object_or_404(Assignment, pk=pk, created_by=request.user)
    if request.method == 'POST':
        form = AssignmentForm(request.POST, request.FILES, instance=assignment)
        if form.is_valid():
            form.save()
            messages.success(request, 'Assignment updated!')
            return redirect('assignment_detail', pk=assignment.pk)
    else:
        form = AssignmentForm(instance=assignment)
    return render(request, 'classroom/assignment_form.html', {
        'form': form, 'classroom': assignment.classroom, 'title': 'Edit Assignment'
    })

@login_required
def assignment_delete(request, pk):
    assignment = get_object_or_404(Assignment, pk=pk, created_by=request.user)
    classroom_pk = assignment.classroom.pk
    if request.method == 'POST':
        assignment.delete()
        messages.success(request, 'Assignment deleted.')
        return redirect('assignment_list', classroom_pk=classroom_pk)
    return render(request, 'classroom/confirm_delete.html', {'object': assignment, 'type': 'Assignment'})

@login_required
def grade_submission(request, pk):
    submission = get_object_or_404(Submission, pk=pk)
    classroom = submission.assignment.classroom
    if classroom.teacher != request.user:
        messages.error(request, 'Only the teacher can grade submissions.')
        return redirect('dashboard')
    if request.method == 'POST':
        form = GradeSubmissionForm(request.POST, instance=submission)
        if form.is_valid():
            graded = form.save(commit=False)
            graded.is_graded = True
            graded.save()
            messages.success(request, f'Submission graded: {graded.marks}/{submission.assignment.total_marks}')
            return redirect('assignment_detail', pk=submission.assignment.pk)
    else:
        form = GradeSubmissionForm(instance=submission)
    return render(request, 'classroom/grade_form.html', {
        'form': form, 'submission': submission
    })

@login_required
def students_list(request, classroom_pk):
    classroom = get_object_or_404(Classroom, pk=classroom_pk, teacher=request.user)
    students = classroom.students.all().select_related('profile')
    return render(request, 'classroom/students_list.html', {
        'classroom': classroom, 'students': students
    })

@login_required
def remove_student(request, classroom_pk, student_pk):
    from django.contrib.auth.models import User
    classroom = get_object_or_404(Classroom, pk=classroom_pk, teacher=request.user)
    student = get_object_or_404(User, pk=student_pk)
    if request.method == 'POST':
        classroom.students.remove(student)
        messages.success(request, f'{student.username} removed from classroom.')
    return redirect('students_list', classroom_pk=classroom_pk)
