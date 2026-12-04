from django.contrib import admin

from .models import (
    Student,
    Meal,
    Booking,
    Attendance,
    WasteRecord
)


admin.site.site_header = "MessMaster Administration"
admin.site.site_title = "MessMaster Admin"
admin.site.index_title = "Management Dashboard"


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):

    list_display = (
        "name",
        "room_number",
        "user",
        "phone",
        "is_active"
    )

    search_fields = (
        "name",
        "room_number",
        "user__username"
    )

    list_filter = ("is_active",)


@admin.register(Meal)
class MealAdmin(admin.ModelAdmin):

    list_display = (
        "date",
        "meal_type",
        "menu_items",
        "is_available"
    )

    list_filter = (
        "date",
        "meal_type",
        "is_available"
    )


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):

    list_display = (
        "student",
        "meal",
        "is_eating",
        "fine_amount",
        "booked_at"
    )

    list_filter = (
        "is_eating",
        "meal__date"
    )

    readonly_fields = ("qr_token",)


@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):

    list_display = (
        "booking",
        "is_present",
        "marked_at",
        "marked_by"
    )

    list_filter = ("is_present",)


@admin.register(WasteRecord)
class WasteRecordAdmin(admin.ModelAdmin):

    list_display = (
        "meal",
        "quantity_kg",
        "cost_per_kg",
        "total_cost",
        "recorded_at"
    )