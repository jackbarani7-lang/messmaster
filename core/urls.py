from django.urls import path
from . import views


urlpatterns = [

    path("", views.home, name="home"),

    path("register/", views.register, name="register"),

    path("login/", views.student_login, name="login"),

    path("logout/", views.student_logout, name="logout"),

    path("dashboard/", views.dashboard, name="dashboard"),

    path("menu/", views.menu, name="menu"),

    path("bookings/", views.bookings, name="bookings"),

    path(
        "booking/<int:meal_id>/toggle/",
        views.toggle_booking,
        name="toggle_booking"
    ),

    path(
        "kitchen-login/",
        views.kitchen_login,
        name="kitchen_login"
    ),

    path("kitchen/", views.kitchen, name="kitchen"),

    path("students/", views.students, name="students"),

    path(
        "attendance/",
        views.attendance,
        name="attendance"
    ),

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

    path(
        "food-waste/",
        views.food_waste,
        name="food_waste"
    ),
]