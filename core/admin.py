from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import (
    User, Department, Position, Staff, Attendance, Payroll,
    LeaveRequest, PerformanceReview, WorkSchedule,
)


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (('Role', {'fields': ('utype',)}),)
    list_display = ('username', 'email', 'utype', 'is_staff', 'is_active')
    list_filter = ('utype', 'is_staff', 'is_active')


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ('id', 'department_name', 'description')
    search_fields = ('department_name',)


@admin.register(Position)
class PositionAdmin(admin.ModelAdmin):
    list_display = ('id', 'position_name', 'salary_range')
    search_fields = ('position_name',)


@admin.register(Staff)
class StaffAdmin(admin.ModelAdmin):
    list_display = ('staff_id', 'full_name', 'department', 'position', 'salary', 'is_active_employee')
    list_filter = ('department', 'position', 'is_active_employee', 'gender')
    search_fields = ('staff_id', 'first_name', 'last_name', 'email')


@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ('staff', 'date', 'checkin', 'checkout', 'status')
    list_filter = ('status', 'date')
    search_fields = ('staff__staff_id', 'staff__first_name')


@admin.register(Payroll)
class PayrollAdmin(admin.ModelAdmin):
    list_display = ('staff', 'month', 'basic_salary', 'deductions', 'bonus', 'net_salary', 'payment_date')
    list_filter = ('month',)
    search_fields = ('staff__staff_id',)


@admin.register(LeaveRequest)
class LeaveRequestAdmin(admin.ModelAdmin):
    list_display = ('staff', 'leave_type', 'start_date', 'end_date', 'status', 'request_date')
    list_filter = ('status', 'leave_type')
    search_fields = ('staff__staff_id',)


@admin.register(PerformanceReview)
class PerformanceReviewAdmin(admin.ModelAdmin):
    list_display = ('staff', 'review_date', 'rating', 'reviewed_by')
    list_filter = ('rating',)
    search_fields = ('staff__staff_id',)


@admin.register(WorkSchedule)
class WorkScheduleAdmin(admin.ModelAdmin):
    list_display = ('staff', 'work_date', 'shift')
    list_filter = ('shift',)
    search_fields = ('staff__staff_id',)


from django.contrib import admin

# Register your models here.
