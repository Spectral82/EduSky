from django.contrib import admin

from lms.models import Course, Lesson, Payment, Subscription


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ("id", "title", "price", "owner", "updated_at")
    search_fields = ("title", "description")


@admin.register(Lesson)
class LessonAdmin(admin.ModelAdmin):
    list_display = ("id", "title", "course", "video_url", "owner")
    list_filter = ("course",)
    search_fields = ("title", "description")


@admin.register(Subscription)
class SubscriptionAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "course")
    search_fields = ("user__email", "course__title")


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = (
        "id", "user", "amount", "payment_method",
        "status", "payment_date", "paid_course", "paid_lesson", "stripe_session_id",
    )
    list_filter = ("payment_method", "status", "paid_course")
    search_fields = ("user__email",)