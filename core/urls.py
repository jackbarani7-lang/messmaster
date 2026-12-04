
from django.urls import path
from . import views

urlpatterns = [
    # Public home page
    path("", views.home, name="home"),

    # Student portal
    path("login/", views.student_login, name="login"),
    path("logout/", views.student_logout, name="logout"),

    path("dashboard/", views.dashboard, name="dashboard"),
    path("menu/", views.menu, name="menu"),

    path(
        "booking/<int:meal_id>/toggle/",
        views.toggle_booking,
        name="toggle_booking"
    ),

    path("bookings/", views.bookings, name="bookings"),

    # Kitchen and staff pages
    path("students/", views.students, name="students"),
    path("kitchen/", views.kitchen, name="kitchen"),

    path("attendance/", views.attendance, name="attendance"),

    path(
        "attendance/mark/<int:booking_id>/",
        views.mark_attendance,
        name="mark_attendance"
    ),

    path(
        "attendance/scan/",
        views.scan_attendance,
        name="scan_attendance"
    ),

    # Food waste
    path("food-waste/", views.food_waste, name="food_waste"),
]
