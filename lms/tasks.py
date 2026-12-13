import logging
from datetime import timedelta

from celery import shared_task
from django.conf import settings
from django.core.mail import send_mass_mail
from django.utils import timezone

from lms.models import Course, Subscription

logger = logging.getLogger(__name__)


@shared_task
def send_course_update_email(course_id):
    """Рассылает письма подписчикам курса об обновлении материалов.

    Выборка подписчиков — одним батч-запросом (values_list),
    отправка — через send_mass_mail (батч), а не по одному письму.
    """
    try:
        course = Course.objects.get(pk=course_id)
    except Course.DoesNotExist:
        logger.warning(f"Курс {course_id} не найден — рассылка отменена")
        return f"Course {course_id} not found"

    subscriber_emails = list(
        Subscription.objects.filter(course=course)
        .exclude(user__email="")
        .values_list("user__email", flat=True)
        .distinct()
    )

    if not subscriber_emails:
        return f"No subscribers for course {course_id}"

    message = (
        f"Обновление курса «{course.title}»",
        "Здравствуйте!\n\n"
        f"В курсе «{course.title}» обновились материалы. "
        "Загляните и посмотрите новое.",
        settings.DEFAULT_FROM_EMAIL,
        subscriber_emails,
    )

    send_mass_mail([message], fail_silently=False)
    logger.info(f"Рассылка по курсу {course_id}: {len(subscriber_emails)} подписчиков")
    return f"Sent to {len(subscriber_emails)} subscribers for course {course_id}"


@shared_task
def check_recent_course_updates():
    """Периодическая задача (beat): находит курсы, обновлённые менее 4 часов
    назад, и запускает для каждого рассылку подписчикам.

    Выборка курсов — батчем, одним SQL-запросом.
    """
    threshold = timezone.now() - timedelta(hours=4)

    recent_course_ids = list(
        Course.objects.filter(updated_at__gte=threshold).values_list("id", flat=True)
    )

    for course_id in recent_course_ids:
        send_course_update_email.delay(course_id)

    return f"Dispatched updates for {len(recent_course_ids)} courses"