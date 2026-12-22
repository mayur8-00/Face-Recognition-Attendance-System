
from django.contrib import admin
from .models import Person, FaceSample, Attendance, Department


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ("name", "created_at")
    search_fields = ("name",)


class FaceSampleInline(admin.TabularInline):
    model = FaceSample
    extra = 0


@admin.register(Person)
class PersonAdmin(admin.ModelAdmin):
    list_display = (
        "full_name",
        "employee_id",
        "department",
        "designation",
        "email",
        "is_active",
        "created_at",
    )

    search_fields = ("full_name", "employee_id", "email")
    list_filter = ("is_active", "department")
    inlines = [FaceSampleInline]


@admin.register(FaceSample)
class FaceSampleAdmin(admin.ModelAdmin):
    list_display = ("person", "created_at")


@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = (
        "person",
        "date",
        "check_in",
        "check_out",
        "status",
        "confidence",
    )
    list_filter = ("date", "status")
    search_fields = ("person__full_name", "person__employee_id")
