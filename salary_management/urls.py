from django.urls import path,include
from django.contrib import admin
from core import views

app_name = 'core'

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('core.urls')),
    # Auth
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    # Dashboard
    path('', views.dashboard, name='dashboard'),

    # Department
    path('departments/', views.department_list, name='department_list'),
    path('departments/<int:pk>/edit/', views.department_edit, name='department_edit'),
    path('departments/<int:pk>/delete/', views.department_delete, name='department_delete'),

    # Position
    path('positions/', views.position_list, name='position_list'),
    path('positions/<int:pk>/edit/', views.position_edit, name='position_edit'),
    path('positions/<int:pk>/delete/', views.position_delete, name='position_delete'),

    # Staff
    path('staff/', views.staff_list, name='staff_list'),
    path('staff/add/', views.staff_add, name='staff_add'),
    path('staff/<int:pk>/', views.staff_detail, name='staff_detail'),
    path('staff/<int:pk>/edit/', views.staff_edit, name='staff_edit'),
    path('staff/<int:pk>/delete/', views.staff_delete, name='staff_delete'),

    # Attendance
    path('attendance/', views.attendance_list, name='attendance_list'),
    path('attendance/<int:pk>/delete/', views.attendance_delete, name='attendance_delete'),

    # Payroll
    path('payroll/', views.payroll_list, name='payroll_list'),
    path('payroll/<int:pk>/delete/', views.payroll_delete, name='payroll_delete'),

    # Leave requests
    path('leave/', views.leave_list, name='leave_list'),
    path('leave/<int:pk>/status/', views.leave_update_status, name='leave_update_status'),
    path('leave/<int:pk>/delete/', views.leave_delete, name='leave_delete'),

    # Performance reviews
    path('reviews/', views.review_list, name='review_list'),
    path('reviews/<int:pk>/delete/', views.review_delete, name='review_delete'),

    # Work schedule
    path('schedule/', views.schedule_list, name='schedule_list'),
    path('schedule/<int:pk>/delete/', views.schedule_delete, name='schedule_delete'),
]