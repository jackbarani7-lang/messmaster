import uuid

from decimal import Decimal
from django.conf import settings
from django.db import models
from django.core.validators import MinValueValidator
from django.utils import timezone
from django.utils.translation import gettext_lazy as _


class Student(models.Model):

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="student_profile"
    )

    name = models.CharField(
        _("Student Name"),
        max_length=100
    )

    room_number = models.CharField(
        _("Room Number"),
        max_length=20,
        unique=True
    )

    phone = models.CharField(
        _("Phone Number"),
        max_length=15,
        blank=True
    )

    is_active = models.BooleanField(default=True)

    joined_at = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:
        ordering = ["room_number"]

    def __str__(self):
        return f"{self.name} - {self.room_number}"


class Meal(models.Model):

    MEAL_CHOICES = [
        ("breakfast", _("Breakfast")),
        ("lunch", _("Lunch")),
        ("dinner", _("Dinner")),
    ]

    date = models.DateField(
        default=timezone.localdate
    )

    meal_type = models.CharField(
        max_length=20,
        choices=MEAL_CHOICES
    )

    menu_items = models.TextField(blank=True)

    is_available = models.BooleanField(default=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["date", "meal_type"],
                name="unique_meal_per_date"
            )
        ]

        ordering = ["date", "meal_type"]

    def __str__(self):
        return f"{self.get_meal_type_display()} - {self.date}"


class Booking(models.Model):

    student = models.ForeignKey(
        Student,
        on_delete=models.CASCADE,
        related_name="bookings"
    )

    meal = models.ForeignKey(
        Meal,
        on_delete=models.CASCADE,
        related_name="bookings"
    )

    is_eating = models.BooleanField(default=True)

    qr_token = models.UUIDField(
        default=uuid.uuid4,
        unique=True,
        editable=False
    )

    booked_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["student", "meal"],
                name="unique_student_meal_booking"
            )
        ]

    @property
    def fine_amount(self):

        if not self.is_eating:
            return Decimal("0.00")

        if self.meal.date >= timezone.localdate():
            return Decimal("0.00")

        attendance = getattr(self, "attendance", None)

        if attendance and not attendance.is_present:
            return Decimal(
                str(getattr(settings, "MEAL_FINE_AMOUNT", 50))
            )

        return Decimal("0.00")

    def __str__(self):
        return f"{self.student} - {self.meal}"


class Attendance(models.Model):

    booking = models.OneToOneField(
        Booking,
        on_delete=models.CASCADE,
        related_name="attendance"
    )

    is_present = models.BooleanField(default=True)

    marked_at = models.DateTimeField(auto_now=True)

    marked_by = models.CharField(
        max_length=100,
        blank=True
    )

    def __str__(self):

        status = "Present" if self.is_present else "Absent"

        return f"{self.booking} - {status}"


class WasteRecord(models.Model):

    meal = models.ForeignKey(
        Meal,
        on_delete=models.CASCADE,
        related_name="waste_records"
    )

    quantity_kg = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        validators=[
            MinValueValidator(Decimal("0.01"))
        ]
    )

    cost_per_kg = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        validators=[
            MinValueValidator(Decimal("0.00"))
        ]
    )

    notes = models.TextField(blank=True)

    recorded_at = models.DateTimeField(
        auto_now_add=True
    )

    @property
    def total_cost(self):
        return self.quantity_kg * self.cost_per_kg

    def __str__(self):
        return f"{self.meal} - {self.quantity_kg} kg"