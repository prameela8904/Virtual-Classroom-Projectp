from django.urls import path
from . import views

urlpatterns = [
    path('dashboard/', views.dashboard, name='dashboard'),

    # Classroom
    path('classroom/create/', views.classroom_create, name='classroom_create'),
    path('classroom/<int:pk>/', views.classroom_detail, name='classroom_detail'),
    path('classroom/<int:pk>/edit/', views.classroom_edit, name='classroom_edit'),
    path('classroom/<int:pk>/delete/', views.classroom_delete, name='classroom_delete'),
    path('classroom/join/', views.join_classroom, name='join_classroom'),
    path('classroom/<int:pk>/leave/', views.leave_classroom, name='leave_classroom'),
    path('classroom/<int:classroom_pk>/students/', views.students_list, name='students_list'),
    path('classroom/<int:classroom_pk>/students/<int:student_pk>/remove/', views.remove_student, name='remove_student'),

    # Materials
    path('classroom/<int:classroom_pk>/materials/', views.material_list, name='material_list'),
    path('classroom/<int:classroom_pk>/materials/add/', views.material_create, name='material_create'),
    path('material/<int:pk>/edit/', views.material_edit, name='material_edit'),
    path('material/<int:pk>/delete/', views.material_delete, name='material_delete'),

    # Announcements
    path('classroom/<int:classroom_pk>/announcements/', views.announcement_list, name='announcement_list'),
    path('classroom/<int:classroom_pk>/announcements/add/', views.announcement_create, name='announcement_create'),
    path('announcement/<int:pk>/edit/', views.announcement_edit, name='announcement_edit'),
    path('announcement/<int:pk>/delete/', views.announcement_delete, name='announcement_delete'),
    path('announcement/<int:announcement_pk>/comment/', views.add_comment, name='add_comment'),

    # Assignments
    path('classroom/<int:classroom_pk>/assignments/', views.assignment_list, name='assignment_list'),
    path('classroom/<int:classroom_pk>/assignments/create/', views.assignment_create, name='assignment_create'),
    path('assignment/<int:pk>/', views.assignment_detail, name='assignment_detail'),
    path('assignment/<int:pk>/edit/', views.assignment_edit, name='assignment_edit'),
    path('assignment/<int:pk>/delete/', views.assignment_delete, name='assignment_delete'),
    path('submission/<int:pk>/grade/', views.grade_submission, name='grade_submission'),
]

