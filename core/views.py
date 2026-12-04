
from datetime import timedelta
from decimal import Decimal

from django.contrib import messages
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from django.utils.translation import gettext as _

from .models import Student, Meal, Booking, Attendance, WasteRecord
from .forms import StudentLoginForm, WasteRecordForm


def get_tomorrow():
    return timezone.localdate() + timedelta(days=1)


def get_or_create_meals(date):
    for meal_type in ["breakfast", "lunch", "dinner"]:
        Meal.objects.get_or_create(
            date=date,
            meal_type=meal_type
        )


# PUBLIC HOME PAGE
def home(request):
    # Staff login already active
    if request.user.is_authenticated and request.user.is_staff:
        if request.user.is_superuser:
            return redirect("/admin/")
        return redirect("kitchen")

    # Student login already active
    if request.session.get("student_id"):
        return redirect("dashboard")

    return render(request, "core/home.html")


# STUDENT LOGIN
def student_login(request):
    if request.session.get("student_id"):
        return redirect("dashboard")

    form = StudentLoginForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        name = form.cleaned_data["name"].strip()
        room = form.cleaned_data["room_number"].strip()

        student = Student.objects.filter(
            name__iexact=name,
            room_number__iexact=room,
            is_active=True
        ).first()

        if student:
            request.session["student_id"] = student.id
            messages.success(request, _("Login successful."))
            return redirect("dashboard")

        messages.error(request, _("Student details not found."))

    return render(request, "core/login.html", {"form": form})


def student_logout(request):
    request.session.flush()
    return redirect("home")


def get_student(request):
    student_id = request.session.get("student_id")

    if not student_id:
        return None

    return Student.objects.filter(
        id=student_id,
        is_active=True
    ).first()


# STUDENT DASHBOARD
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

    bookings = {
        booking.meal_id: booking
        for booking in Booking.objects.filter(
            student=student,
            meal__date=tomorrow
        )
    }

    meal_data = [
        {
            "meal": meal,
            "booking": bookings.get(meal.id)
        }
        for meal in meals
    ]

    return render(request, "core/dashboard.html", {
        "student": student,
        "meal_data": meal_data,
        "tomorrow": tomorrow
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


def toggle_booking(request, meal_id):
    student = get_student(request)

    if not student:
        return redirect("login")

    if request.method != "POST":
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

    messages.success(request, _("Meal preference updated."))
    return redirect("dashboard")


def bookings(request):
    student = get_student(request)

    if not student:
        return redirect("login")

    records = Booking.objects.filter(
        student=student
    ).select_related("meal").order_by("-meal__date")

    return render(request, "core/bookings.html", {
        "student": student,
        "records": records
    })


# STAFF PAGES
def students(request):
    if not request.user.is_authenticated or not request.user.is_staff:
        return redirect("/admin/login/?next=/students/")

    return render(request, "core/students.html", {
        "students": Student.objects.all()
    })


def kitchen(request):
    if not request.user.is_authenticated or not request.user.is_staff:
        return redirect("/admin/login/?next=/kitchen/")

    selected_date = request.GET.get("date") or get_tomorrow()
    meals = Meal.objects.filter(date=selected_date)

    meal_summary = []

    for meal in meals:
        expected = Booking.objects.filter(
            meal=meal,
            is_eating=True
        ).count()

        present = Attendance.objects.filter(
            booking__meal=meal,
            booking__is_eating=True,
            is_present=True
        ).count()

        absent = Attendance.objects.filter(
            booking__meal=meal,
            booking__is_eating=True,
            is_present=False
        ).count()

        meal_summary.append({
            "meal": meal,
            "expected": expected,
            "present": present,
            "absent": absent
        })

    return render(request, "core/kitchen.html", {
        "meal_summary": meal_summary,
        "selected_date": selected_date
    })


def attendance(request):
    if not request.user.is_authenticated or not request.user.is_staff:
        return redirect("/admin/login/?next=/attendance/")

    selected_date = request.GET.get("date") or get_tomorrow()

    bookings_list = Booking.objects.filter(
        meal__date=selected_date,
        is_eating=True
    ).select_related("student", "meal")

    return render(request, "core/attendance.html", {
        "bookings": bookings_list,
        "selected_date": selected_date
    })


def mark_attendance(request, booking_id):
    if not request.user.is_authenticated or not request.user.is_staff:
        return redirect("/admin/login/?next=/attendance/")

    if request.method == "POST":
        booking = get_object_or_404(Booking, id=booking_id)

        status = request.POST.get("status") == "present"

        Attendance.objects.update_or_create(
            booking=booking,
            defaults={
                "is_present": status,
                "marked_by": request.user.username
            }
        )

        messages.success(request, _("Attendance updated."))

    return redirect("attendance")


def scan_attendance(request):
    if not request.user.is_authenticated or not request.user.is_staff:
        return redirect("/admin/login/?next=/attendance/")

    if request.method == "POST":
        token = request.POST.get("token", "").strip()

        booking = Booking.objects.filter(
            qr_token=token,
            is_eating=True,
            meal__date=get_tomorrow()
        ).first()

        if booking:
            Attendance.objects.update_or_create(
                booking=booking,
                defaults={
                    "is_present": True,
                    "marked_by": request.user.username
                }
            )

            messages.success(
                request,
                _("QR attendance marked successfully.")
            )
        else:
            messages.error(
                request,
                _("Invalid QR code or booking not found.")
            )

    return redirect("attendance")


# FOOD WASTE
def food_waste(request):
    if not request.user.is_authenticated or not request.user.is_staff:
        return redirect("/admin/login/?next=/food-waste/")

    form = WasteRecordForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, _("Food waste record saved."))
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
        meal__date__lte=timezone.localdate(),
        attendance__is_present=False
    ).select_related("student", "meal")

    return render(request, "core/food_waste.html", {
        "form": form,
        "records": records,
        "total_kg": total_kg,
        "total_cost": total_cost,
        "no_show": no_show
    })
