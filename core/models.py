from django.contrib.auth.models import AbstractUser
from django.db import models
from django.urls import reverse


class User(AbstractUser):
    """Custom user model. Uses Django's built-in secure auth (hashed passwords,
    sessions, permissions) instead of storing plain-text passwords."""

    class UType(models.TextChoices):
        ADMIN = 'admin', 'Admin'
        EMPLOYEE = 'employee', 'Employee'

    utype = models.CharField(max_length=20, choices=UType.choices, default=UType.EMPLOYEE)

    def __str__(self):
        return f"{self.username} ({self.get_utype_display()})"

    @property
    def is_admin_user(self):
        return self.utype == self.UType.ADMIN


class Department(models.Model):
    department_name = models.CharField(max_length=100, unique=True)
    description = models.CharField(max_length=255, blank=True)

    class Meta:
        ordering = ['department_name']

    def __str__(self):
        return self.department_name


class Position(models.Model):
    position_name = models.CharField(max_length=100)
    description = models.CharField(max_length=255, blank=True)
    salary_range = models.CharField(max_length=60, blank=True, help_text="e.g. 30000-50000")

    class Meta:
        ordering = ['position_name']

    def __str__(self):
        return self.position_name


class Staff(models.Model):
    class Gender(models.TextChoices):
        MALE = 'M', 'Male'
        FEMALE = 'F', 'Female'
        OTHER = 'O', 'Other'

    user = models.OneToOneField(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='staff_profile')
    staff_id = models.CharField(max_length=20, unique=True, help_text="Auto-generated staff code, e.g. STF-0001")
    first_name = models.CharField(max_length=30)
    last_name = models.CharField(max_length=30)
    gender = models.CharField(max_length=1, choices=Gender.choices, default=Gender.OTHER)
    date_of_birth = models.DateField(null=True, blank=True)
    email = models.EmailField(max_length=100, unique=True)
    phone = models.CharField(max_length=20, blank=True)
    position = models.ForeignKey(Position, on_delete=models.SET_NULL, null=True, blank=True, related_name='staff')
    department = models.ForeignKey(Department, on_delete=models.SET_NULL, null=True, blank=True, related_name='staff')
    address = models.CharField(max_length=150, blank=True)
    salary = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    date_hired = models.DateField(null=True, blank=True)
    is_active_employee = models.BooleanField(default=True)

    class Meta:
        ordering = ['staff_id']

    def __str__(self):
        return f"{self.staff_id} - {self.first_name} {self.last_name}"

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"

    def get_absolute_url(self):
        return reverse('core:staff_detail', args=[self.pk])


class Attendance(models.Model):
    class Status(models.TextChoices):
        PRESENT = 'Present', 'Present'
        ABSENT = 'Absent', 'Absent'
        LATE = 'Late', 'Late'
        HALF_DAY = 'Half Day', 'Half Day'
        ON_LEAVE = 'On Leave', 'On Leave'

    staff = models.ForeignKey(Staff, on_delete=models.CASCADE, related_name='attendance_records')
    date = models.DateField()
    checkin = models.TimeField(null=True, blank=True)
    checkout = models.TimeField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PRESENT)

    class Meta:
        ordering = ['-date']
        unique_together = ('staff', 'date')

    def __str__(self):
        return f"{self.staff.staff_id} - {self.date} ({self.status})"


class Payroll(models.Model):
    staff = models.ForeignKey(Staff, on_delete=models.CASCADE, related_name='payroll_records')
    month = models.CharField(max_length=20, help_text="e.g. January 2026")
    basic_salary = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    deductions = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    bonus = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    net_salary = models.DecimalField(max_digits=10, decimal_places=2, default=0, editable=False)
    payment_date = models.DateField(null=True, blank=True)

    class Meta:
        ordering = ['-payment_date']
        unique_together = ('staff', 'month')

    def save(self, *args, **kwargs):
        self.net_salary = (self.basic_salary or 0) + (self.bonus or 0) - (self.deductions or 0)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.staff.staff_id} - {self.month}"


class LeaveRequest(models.Model):
    class LeaveType(models.TextChoices):
        SICK = 'Sick', 'Sick Leave'
        CASUAL = 'Casual', 'Casual Leave'
        ANNUAL = 'Annual', 'Annual Leave'
        UNPAID = 'Unpaid', 'Unpaid Leave'
        OTHER = 'Other', 'Other'

    class Status(models.TextChoices):
        PENDING = 'Pending', 'Pending'
        APPROVED = 'Approved', 'Approved'
        REJECTED = 'Rejected', 'Rejected'

    staff = models.ForeignKey(Staff, on_delete=models.CASCADE, related_name='leave_requests')
    leave_type = models.CharField(max_length=20, choices=LeaveType.choices, default=LeaveType.CASUAL)
    start_date = models.DateField()
    end_date = models.DateField()
    reason = models.CharField(max_length=255, blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    request_date = models.DateField(auto_now_add=True)

    class Meta:
        ordering = ['-request_date']

    def __str__(self):
        return f"{self.staff.staff_id} - {self.leave_type} ({self.status})"

    @property
    def days_requested(self):
        return (self.end_date - self.start_date).days + 1


class PerformanceReview(models.Model):
    staff = models.ForeignKey(Staff, on_delete=models.CASCADE, related_name='performance_reviews')
    review_date = models.DateField()
    rating = models.PositiveSmallIntegerField(help_text="Rating out of 5", default=3)
    comments = models.CharField(max_length=255, blank=True)
    reviewed_by = models.CharField(max_length=60, blank=True)

    class Meta:
        ordering = ['-review_date']

    def __str__(self):
        return f"{self.staff.staff_id} - {self.review_date} ({self.rating}/5)"


class WorkSchedule(models.Model):
    class Shift(models.TextChoices):
        MORNING = 'Morning', 'Morning'
        EVENING = 'Evening', 'Evening'
        NIGHT = 'Night', 'Night'
        OFF = 'Off', 'Day Off'

    staff = models.ForeignKey(Staff, on_delete=models.CASCADE, related_name='work_schedules')
    work_date = models.DateField()
    shift = models.CharField(max_length=20, choices=Shift.choices, default=Shift.MORNING)
    notes = models.CharField(max_length=150, blank=True)

    class Meta:
        ordering = ['-work_date']
        unique_together = ('staff', 'work_date')

    def __str__(self):
        return f"{self.staff.staff_id} - {self.work_date} ({self.shift})"


from django.db import models

# Create your models here.
