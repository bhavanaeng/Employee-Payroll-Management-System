from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import (
    User, Department, Position, Staff, Attendance, Payroll,
    LeaveRequest, PerformanceReview, WorkSchedule,
)

BASE_WIDGET_CLASS = 'form-control'


def _style(fields):
    for f in fields.values():
        existing = f.widget.attrs.get('class', '')
        f.widget.attrs['class'] = (existing + ' ' + BASE_WIDGET_CLASS).strip()
    return fields


class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ('username', 'email', 'utype', 'password1', 'password2')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        _style(self.fields)


class LoginForm(forms.Form):
    username = forms.CharField(widget=forms.TextInput(attrs={'class': BASE_WIDGET_CLASS, 'autofocus': True}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={'class': BASE_WIDGET_CLASS}))


class DepartmentForm(forms.ModelForm):
    class Meta:
        model = Department
        fields = '__all__'
        widgets = {
            'department_name': forms.TextInput(attrs={'class': BASE_WIDGET_CLASS}),
            'description': forms.Textarea(attrs={'class': BASE_WIDGET_CLASS, 'rows': 3}),
        }


class PositionForm(forms.ModelForm):
    class Meta:
        model = Position
        fields = '__all__'
        widgets = {
            'position_name': forms.TextInput(attrs={'class': BASE_WIDGET_CLASS}),
            'description': forms.Textarea(attrs={'class': BASE_WIDGET_CLASS, 'rows': 3}),
            'salary_range': forms.TextInput(attrs={'class': BASE_WIDGET_CLASS}),
        }


class StaffForm(forms.ModelForm):
    class Meta:
        model = Staff
        exclude = ('staff_id', 'user')
        widgets = {
            'first_name': forms.TextInput(attrs={'class': BASE_WIDGET_CLASS}),
            'last_name': forms.TextInput(attrs={'class': BASE_WIDGET_CLASS}),
            'gender': forms.Select(attrs={'class': BASE_WIDGET_CLASS}),
            'date_of_birth': forms.DateInput(attrs={'class': BASE_WIDGET_CLASS, 'type': 'date'}),
            'email': forms.EmailInput(attrs={'class': BASE_WIDGET_CLASS}),
            'phone': forms.TextInput(attrs={'class': BASE_WIDGET_CLASS}),
            'position': forms.Select(attrs={'class': BASE_WIDGET_CLASS}),
            'department': forms.Select(attrs={'class': BASE_WIDGET_CLASS}),
            'address': forms.TextInput(attrs={'class': BASE_WIDGET_CLASS}),
            'salary': forms.NumberInput(attrs={'class': BASE_WIDGET_CLASS}),
            'date_hired': forms.DateInput(attrs={'class': BASE_WIDGET_CLASS, 'type': 'date'}),
            'is_active_employee': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class AttendanceForm(forms.ModelForm):
    class Meta:
        model = Attendance
        fields = '__all__'
        widgets = {
            'staff': forms.Select(attrs={'class': BASE_WIDGET_CLASS}),
            'date': forms.DateInput(attrs={'class': BASE_WIDGET_CLASS, 'type': 'date'}),
            'checkin': forms.TimeInput(attrs={'class': BASE_WIDGET_CLASS, 'type': 'time'}),
            'checkout': forms.TimeInput(attrs={'class': BASE_WIDGET_CLASS, 'type': 'time'}),
            'status': forms.Select(attrs={'class': BASE_WIDGET_CLASS}),
        }


class PayrollForm(forms.ModelForm):
    class Meta:
        model = Payroll
        exclude = ('net_salary',)
        widgets = {
            'staff': forms.Select(attrs={'class': BASE_WIDGET_CLASS}),
            'month': forms.TextInput(attrs={'class': BASE_WIDGET_CLASS, 'placeholder': 'e.g. January 2026'}),
            'basic_salary': forms.NumberInput(attrs={'class': BASE_WIDGET_CLASS}),
            'deductions': forms.NumberInput(attrs={'class': BASE_WIDGET_CLASS}),
            'bonus': forms.NumberInput(attrs={'class': BASE_WIDGET_CLASS}),
            'payment_date': forms.DateInput(attrs={'class': BASE_WIDGET_CLASS, 'type': 'date'}),
        }


class LeaveRequestForm(forms.ModelForm):
    class Meta:
        model = LeaveRequest
        exclude = ('request_date', 'status')
        widgets = {
            'staff': forms.Select(attrs={'class': BASE_WIDGET_CLASS}),
            'leave_type': forms.Select(attrs={'class': BASE_WIDGET_CLASS}),
            'start_date': forms.DateInput(attrs={'class': BASE_WIDGET_CLASS, 'type': 'date'}),
            'end_date': forms.DateInput(attrs={'class': BASE_WIDGET_CLASS, 'type': 'date'}),
            'reason': forms.Textarea(attrs={'class': BASE_WIDGET_CLASS, 'rows': 2}),
        }


class LeaveStatusForm(forms.ModelForm):
    class Meta:
        model = LeaveRequest
        fields = ('status',)
        widgets = {'status': forms.Select(attrs={'class': BASE_WIDGET_CLASS})}


class PerformanceReviewForm(forms.ModelForm):
    class Meta:
        model = PerformanceReview
        fields = '__all__'
        widgets = {
            'staff': forms.Select(attrs={'class': BASE_WIDGET_CLASS}),
            'review_date': forms.DateInput(attrs={'class': BASE_WIDGET_CLASS, 'type': 'date'}),
            'rating': forms.NumberInput(attrs={'class': BASE_WIDGET_CLASS, 'min': 1, 'max': 5}),
            'comments': forms.Textarea(attrs={'class': BASE_WIDGET_CLASS, 'rows': 3}),
            'reviewed_by': forms.TextInput(attrs={'class': BASE_WIDGET_CLASS}),
        }


class WorkScheduleForm(forms.ModelForm):
    class Meta:
        model = WorkSchedule
        fields = '__all__'
        widgets = {
            'staff': forms.Select(attrs={'class': BASE_WIDGET_CLASS}),
            'work_date': forms.DateInput(attrs={'class': BASE_WIDGET_CLASS, 'type': 'date'}),
            'shift': forms.Select(attrs={'class': BASE_WIDGET_CLASS}),
            'notes': forms.TextInput(attrs={'class': BASE_WIDGET_CLASS}),
        }