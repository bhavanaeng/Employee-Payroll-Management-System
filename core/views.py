from django.contrib import messages
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db.models import Sum, Avg, Count
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone

from forms import (
    RegisterForm, LoginForm, DepartmentForm, PositionForm, StaffForm,
    AttendanceForm, PayrollForm, LeaveRequestForm, LeaveStatusForm,
    PerformanceReviewForm, WorkScheduleForm,
)
from .models import (
    Department, Position, Staff, Attendance, Payroll,
    LeaveRequest, PerformanceReview, WorkSchedule,
)


def is_admin(user):
    return user.is_authenticated and user.utype == 'admin'


# ---------------------------------------------------------------------------
# Authentication
# ---------------------------------------------------------------------------

def register_view(request):
    if request.user.is_authenticated:
        return redirect('core:dashboard')
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(request, 'Account created successfully. Please log in.')
            return redirect('core:login')
    else:
        form = RegisterForm()
    return render(request, 'core/auth/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('core:dashboard')
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            user = authenticate(
                request,
                username=form.cleaned_data['username'],
                password=form.cleaned_data['password'],
            )
            if user is not None:
                login(request, user)
                return redirect('core:dashboard')
            messages.error(request, 'Invalid username or password.')
    else:
        form = LoginForm()
    return render(request, 'core/auth/login.html', {'form': form})


@login_required
def logout_view(request):
    logout(request)
    return redirect('core:login')


# ---------------------------------------------------------------------------
# Dashboard
# ---------------------------------------------------------------------------

@login_required
def dashboard(request):
    context = {
        'total_staff': Staff.objects.filter(is_active_employee=True).count(),
        'total_departments': Department.objects.count(),
        'pending_leaves': LeaveRequest.objects.filter(status='Pending').count(),
        'monthly_payroll': Payroll.objects.filter(
            month=timezone.now().strftime('%B %Y')
        ).aggregate(total=Sum('net_salary'))['total'] or 0,
        'recent_leaves': LeaveRequest.objects.select_related('staff').order_by('-request_date')[:5],
        'recent_payroll': Payroll.objects.select_related('staff').order_by('-payment_date')[:5],
        'today_attendance': Attendance.objects.filter(date=timezone.now().date()).count(),
    }
    return render(request, 'core/dashboard.html', context)


# ---------------------------------------------------------------------------
# Generic helpers for simple CRUD sections
# ---------------------------------------------------------------------------

def _list_create(request, model, form_class, template, extra_context=None, order_by=None):
    qs = model.objects.all()
    if order_by:
        qs = qs.order_by(order_by)
    if request.method == 'POST':
        form = form_class(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, f'{model.__name__} added successfully.')
            return redirect(request.path)
    else:
        form = form_class()
    context = {'objects': qs, 'form': form}
    if extra_context:
        context.update(extra_context)
    return render(request, template, context)


# ---------------------------------------------------------------------------
# Department
# ---------------------------------------------------------------------------

@login_required
@user_passes_test(is_admin)
def department_list(request):
    return _list_create(request, Department, DepartmentForm, 'core/department/list.html')


@login_required
@user_passes_test(is_admin)
def department_edit(request, pk):
    obj = get_object_or_404(Department, pk=pk)
    if request.method == 'POST':
        form = DepartmentForm(request.POST, instance=obj)
        if form.is_valid():
            form.save()
            messages.success(request, 'Department updated.')
            return redirect('core:department_list')
    else:
        form = DepartmentForm(instance=obj)
    return render(request, 'core/department/edit.html', {'form': form, 'object': obj})


@login_required
@user_passes_test(is_admin)
def department_delete(request, pk):
    obj = get_object_or_404(Department, pk=pk)
    obj.delete()
    messages.success(request, 'Department deleted.')
    return redirect('core:department_list')


# ---------------------------------------------------------------------------
# Position
# ---------------------------------------------------------------------------

@login_required
@user_passes_test(is_admin)
def position_list(request):
    return _list_create(request, Position, PositionForm, 'core/position/list.html')


@login_required
@user_passes_test(is_admin)
def position_edit(request, pk):
    obj = get_object_or_404(Position, pk=pk)
    if request.method == 'POST':
        form = PositionForm(request.POST, instance=obj)
        if form.is_valid():
            form.save()
            messages.success(request, 'Position updated.')
            return redirect('core:position_list')
    else:
        form = PositionForm(instance=obj)
    return render(request, 'core/position/edit.html', {'form': form, 'object': obj})


@login_required
@user_passes_test(is_admin)
def position_delete(request, pk):
    obj = get_object_or_404(Position, pk=pk)
    obj.delete()
    messages.success(request, 'Position deleted.')
    return redirect('core:position_list')


# ---------------------------------------------------------------------------
# Staff
# ---------------------------------------------------------------------------

def _generate_staff_id():
    last = Staff.objects.order_by('-id').first()
    next_num = (last.id + 1) if last else 1
    return f"STF-{next_num:04d}"


@login_required
@user_passes_test(is_admin)
def staff_list(request):
    query = request.GET.get('q', '')
    staff = Staff.objects.select_related('department', 'position').all()
    if query:
        staff = staff.filter(first_name__icontains=query) | staff.filter(last_name__icontains=query) | staff.filter(
            staff_id__icontains=query)
    return render(request, 'core/staff/list.html', {'objects': staff, 'query': query})


@login_required
@user_passes_test(is_admin)
def staff_add(request):
    if request.method == 'POST':
        form = StaffForm(request.POST)
        if form.is_valid():
            staff = form.save(commit=False)
            staff.staff_id = _generate_staff_id()
            staff.save()
            messages.success(request, f'Staff member {staff.full_name} added ({staff.staff_id}).')
            return redirect('core:staff_list')
    else:
        form = StaffForm()
    return render(request, 'core/staff/form.html', {'form': form, 'title': 'Add Staff'})


@login_required
@user_passes_test(is_admin)
def staff_edit(request, pk):
    obj = get_object_or_404(Staff, pk=pk)
    if request.method == 'POST':
        form = StaffForm(request.POST, instance=obj)
        if form.is_valid():
            form.save()
            messages.success(request, 'Staff record updated.')
            return redirect('core:staff_list')
    else:
        form = StaffForm(instance=obj)
    return render(request, 'core/staff/form.html', {'form': form, 'title': 'Edit Staff', 'object': obj})


@login_required
@user_passes_test(is_admin)
def staff_detail(request, pk):
    obj = get_object_or_404(Staff, pk=pk)
    context = {
        'object': obj,
        'attendance': obj.attendance_records.all()[:10],
        'payroll': obj.payroll_records.all()[:10],
        'leaves': obj.leave_requests.all()[:10],
        'reviews': obj.performance_reviews.all()[:10],
    }
    return render(request, 'core/staff/detail.html', context)


@login_required
@user_passes_test(is_admin)
def staff_delete(request, pk):
    obj = get_object_or_404(Staff, pk=pk)
    obj.delete()
    messages.success(request, 'Staff member removed.')
    return redirect('core:staff_list')


# ---------------------------------------------------------------------------
# Attendance
# ---------------------------------------------------------------------------

@login_required
def attendance_list(request):
    records = Attendance.objects.select_related('staff').all()
    if request.method == 'POST':
        form = AttendanceForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Attendance recorded.')
            return redirect('core:attendance_list')
    else:
        form = AttendanceForm()
    return render(request, 'core/attendance/list.html', {'objects': records, 'form': form})


@login_required
def attendance_delete(request, pk):
    obj = get_object_or_404(Attendance, pk=pk)
    obj.delete()
    messages.success(request, 'Attendance record deleted.')
    return redirect('core:attendance_list')


# ---------------------------------------------------------------------------
# Payroll
# ---------------------------------------------------------------------------

@login_required
@user_passes_test(is_admin)
def payroll_list(request):
    records = Payroll.objects.select_related('staff').all()
    if request.method == 'POST':
        form = PayrollForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Payroll entry created.')
            return redirect('core:payroll_list')
    else:
        form = PayrollForm()
    return render(request, 'core/payroll/list.html', {'objects': records, 'form': form})


@login_required
@user_passes_test(is_admin)
def payroll_delete(request, pk):
    obj = get_object_or_404(Payroll, pk=pk)
    obj.delete()
    messages.success(request, 'Payroll entry deleted.')
    return redirect('core:payroll_list')


# ---------------------------------------------------------------------------
# Leave Requests
# ---------------------------------------------------------------------------

@login_required
def leave_list(request):
    records = LeaveRequest.objects.select_related('staff').all()
    if request.method == 'POST':
        form = LeaveRequestForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Leave request submitted.')
            return redirect('core:leave_list')
    else:
        form = LeaveRequestForm()
    return render(request, 'core/leave/list.html', {'objects': records, 'form': form})


@login_required
@user_passes_test(is_admin)
def leave_update_status(request, pk):
    obj = get_object_or_404(LeaveRequest, pk=pk)
    if request.method == 'POST':
        form = LeaveStatusForm(request.POST, instance=obj)
        if form.is_valid():
            form.save()
            messages.success(request, f'Leave request {obj.status.lower()}.')
    return redirect('core:leave_list')


@login_required
def leave_delete(request, pk):
    obj = get_object_or_404(LeaveRequest, pk=pk)
    obj.delete()
    messages.success(request, 'Leave request deleted.')
    return redirect('core:leave_list')


# ---------------------------------------------------------------------------
# Performance Reviews
# ---------------------------------------------------------------------------

@login_required
@user_passes_test(is_admin)
def review_list(request):
    records = PerformanceReview.objects.select_related('staff').all()
    if request.method == 'POST':
        form = PerformanceReviewForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Performance review added.')
            return redirect('core:review_list')
    else:
        form = PerformanceReviewForm()
    return render(request, 'core/review/list.html', {'objects': records, 'form': form})


@login_required
@user_passes_test(is_admin)
def review_delete(request, pk):
    obj = get_object_or_404(PerformanceReview, pk=pk)
    obj.delete()
    messages.success(request, 'Performance review deleted.')
    return redirect('core:review_list')


# ---------------------------------------------------------------------------
# Work Schedule
# ---------------------------------------------------------------------------

@login_required
def schedule_list(request):
    records = WorkSchedule.objects.select_related('staff').all()
    if request.method == 'POST':
        form = WorkScheduleForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Schedule entry added.')
            return redirect('core:schedule_list')
    else:
        form = WorkScheduleForm()
    return render(request, 'core/schedule/list.html', {'objects': records, 'form': form})


@login_required
def schedule_delete(request, pk):
    obj = get_object_or_404(WorkSchedule, pk=pk)
    obj.delete()
    messages.success(request, 'Schedule entry deleted.')
    return redirect('core:schedule_list')


from django.shortcuts import render

# Create your views here.
