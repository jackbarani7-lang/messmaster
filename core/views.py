import uuid

from datetime import timedelta, time
from decimal import Decimal

from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import user_passes_test
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from django.utils.dateparse import parse_date
from django.views.decorators.http import require_POST

from .models import Student, Meal, Booking, Attendance, WasteRecord

from .forms import (
    StudentLoginForm,
    StudentRegistrationForm,
    WasteRecordForm
)


def get_tomorrow():
    return timezone.localdate() + timedelta(days=1)


def booking_closed():
    return timezone.localtime().time() >= time(20, 0)


def get_or_create_meals(date):
    for meal_type in ["breakfast", "lunch", "dinner"]:
        Meal.objects.get_or_create(
            date=date,
            meal_type=meal_type
        )


def get_student(request):

    if not request.user.is_authenticated:
        return None

    return Student.objects.filter(
        user=request.user,
        is_active=True
    ).first()


def selected_day(request, default):

    try:
        return parse_date(
            request.GET.get("date", "")
        ) or default

    except ValueError:
        return default


def kitchen_required(view):
    return user_passes_test(
        lambda user: user.is_authenticated and (
            user.is_superuser or
            user.groups.filter(name="Kitchen").exists()
        ),
        login_url="kitchen_login"
    )(view)


def home(request):

    if request.user.is_authenticated:

        if request.user.is_superuser:
            return redirect("admin:index")

        if request.user.groups.filter(
            name="Kitchen"
        ).exists():
            return redirect("kitchen")

        if get_student(request):
            return redirect("dashboard")

    return render(request, "core/home.html")


def register(request):

    form = StudentRegistrationForm(
        request.POST or None
    )

    if request.method == "POST" and form.is_valid():

        form.save()

        messages.success(
            request,
            "Registration successful. Please login."
        )

        return redirect("login")

    return render(
        request,
        "core/register.html",
        {"form": form}
    )


def student_login(request):

    form = StudentLoginForm(
        request,
        data=request.POST or None
    )

    if request.method == "POST" and form.is_valid():

        user = form.get_user()

        if Student.objects.filter(
            user=user,
            is_active=True
        ).exists():

            login(request, user)
            return redirect("dashboard")

        messages.error(
            request,
            "Active student account required."
        )

    return render(
        request,
        "core/login.html",
        {"form": form}
    )


def kitchen_login(request):

    form = StudentLoginForm(
        request,
        data=request.POST or None
    )

    if request.method == "POST" and form.is_valid():

        user = form.get_user()

        if user.is_superuser or user.groups.filter(
            name="Kitchen"
        ).exists():

            login(request, user)
            return redirect("kitchen")

        messages.error(
            request,
            "Kitchen access denied."
        )

    return render(
        request,
        "core/kitchen_login.html",
        {"form": form}
    )


@require_POST
def student_logout(request):

    logout(request)
    return redirect("home")


def dashboard(request):

    student = get_student(request)

    if not student:
        return redirect("login")

    tomorrow = get_tomorrow()

    get_or_create_meals(tomorrow)

    meals = Meal.objects.filter(
        date=tomorrow,
        is_available=True
    )

    records = {
        booking.meal_id: booking
        for booking in Booking.objects.filter(
            student=student,
            meal__date=tomorrow
        )
    }

    meal_data = [
        {
            "meal": meal,
            "booking": records.get(meal.id)
        }
        for meal in meals
    ]

    return render(request, "core/dashboard.html", {
        "student": student,
        "meal_data": meal_data,
        "tomorrow": tomorrow,
        "booking_closed": booking_closed()
    })


def menu(request):

    student = get_student(request)

    if not student:
        return redirect("login")

    tomorrow = get_tomorrow()
    get_or_create_meals(tomorrow)

    meals = Meal.objects.filter(date=tomorrow)

    return render(request, "core/menu.html", {
        "student": student,
        "meals": meals
    })


@require_POST
def toggle_booking(request, meal_id):

    student = get_student(request)

    if not student:
        return redirect("login")

    if booking_closed():

        messages.error(
            request,
            "Booking closed after 8 PM."
        )

        return redirect("dashboard")

    meal = get_object_or_404(
        Meal,
        id=meal_id,
        date=get_tomorrow(),
        is_available=True
    )

    booking, created = Booking.objects.get_or_create(
        student=student,
        meal=meal,
        defaults={"is_eating": True}
    )

    if not created:

        booking.is_eating = not booking.is_eating
        booking.save()

    messages.success(
        request,
        "Meal preference updated."
    )

    return redirect("dashboard")


def bookings(request):

    student = get_student(request)

    if not student:
        return redirect("login")

    records = Booking.objects.filter(
        student=student
    ).select_related(
        "meal", "attendance"
    ).order_by("-meal__date")

    total_fine = sum(
        (record.fine_amount for record in records),
        Decimal("0.00")
    )

    return render(request, "core/bookings.html", {
        "student": student,
        "records": records,
        "total_fine": total_fine
    })


@user_passes_test(
    lambda user: user.is_superuser,
    login_url="admin:login"
)
def students(request):

    return render(request, "core/students.html", {
        "students": Student.objects.all()
    })


@kitchen_required
def kitchen(request):

    selected_date = selected_day(
        request,
        get_tomorrow()
    )

    meals = Meal.objects.filter(
        date=selected_date
    )

    meal_summary = []

    for meal in meals:

        confirmed = Booking.objects.filter(
            meal=meal,
            is_eating=True
        )

        expected = confirmed.count()

        present = confirmed.filter(
            attendance__is_present=True
        ).count()

        absent = confirmed.filter(
            attendance__is_present=False
        ).count()

        meal_summary.append({
            "meal": meal,
            "expected": expected,
            "present": present,
            "absent": absent,
            "pending": expected - present - absent
        })

    return render(request, "core/kitchen.html", {
        "meal_summary": meal_summary,
        "selected_date": selected_date
    })


@kitchen_required
def attendance(request):

    selected_date = selected_day(
        request,
        timezone.localdate()
    )

    bookings_list = Booking.objects.filter(
        meal__date=selected_date,
        is_eating=True
    ).select_related(
        "student", "meal", "attendance"
    )

    return render(request, "core/attendance.html", {
        "bookings": bookings_list,
        "selected_date": selected_date
    })


@kitchen_required
@require_POST
def mark_attendance(request, booking_id):

    booking = get_object_or_404(
        Booking,
        id=booking_id,
        is_eating=True,
        meal__date=timezone.localdate()
    )

    status = request.POST.get("status")

    if status not in ["present", "absent"]:

        messages.error(
            request,
            "Invalid attendance status."
        )

        return redirect("attendance")

    Attendance.objects.update_or_create(
        booking=booking,
        defaults={
            "is_present": status == "present",
            "marked_by": request.user.username
        }
    )

    messages.success(
        request,
        "Attendance updated."
    )

    return redirect("attendance")


@kitchen_required
@require_POST
def scan_attendance(request):

    token = request.POST.get("token", "").strip()

    try:
        token = uuid.UUID(token)

    except ValueError:

        messages.error(
            request,
            "Invalid QR code."
        )

        return redirect("attendance")

    booking = Booking.objects.filter(
        qr_token=token,
        is_eating=True,
        meal__date=timezone.localdate()
    ).first()

    if not booking:

        messages.error(
            request,
            "Invalid or expired meal booking."
        )

        return redirect("attendance")

    if Attendance.objects.filter(
        booking=booking,
        is_present=True
    ).exists():

        messages.warning(
            request,
            "Attendance already marked."
        )

        return redirect("attendance")

    Attendance.objects.update_or_create(
        booking=booking,
        defaults={
            "is_present": True,
            "marked_by": request.user.username
        }
    )

    messages.success(
        request,
        "QR attendance marked successfully."
    )

    return redirect("attendance")


@kitchen_required
def food_waste(request):

    form = WasteRecordForm(
        request.POST or None
    )

    if request.method == "POST" and form.is_valid():

        form.save()

        messages.success(
            request,
            "Food waste record saved."
        )

        return redirect("food_waste")

    records = WasteRecord.objects.select_related(
        "meal"
    ).order_by("-recorded_at")

    total_kg = sum(
        (record.quantity_kg for record in records),
        Decimal("0.00")
    )

    total_cost = sum(
        (record.total_cost for record in records),
        Decimal("0.00")
    )

    no_show = Booking.objects.filter(
        is_eating=True,
        meal__date__lt=timezone.localdate(),
        attendance__is_present=False
    ).select_related("student", "meal", "attendance")

    total_fine = sum(
        (booking.fine_amount for booking in no_show),
        Decimal("0.00")
    )

    return render(request, "core/food_waste.html", {
        "form": form,
        "records": records,
        "total_kg": total_kg,
        "total_cost": total_cost,
        "no_show": no_show,
        "total_fine": total_fine
    })