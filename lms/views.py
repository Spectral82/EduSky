from django.shortcuts import get_object_or_404
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import generics, status, viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from lms import services
from lms.models import Course, Lesson, Payment, Subscription
from lms.paginators import CoursePaginator, LessonPaginator
from lms.serializers import CourseSerializer, LessonSerializer, PaymentSerializer
from lms.tasks import send_course_update_email
from users.permissions import IsModer, IsOwner


class CourseViewSet(viewsets.ModelViewSet):
    """CRUD для курса. Права раздаются по action."""

    queryset = Course.objects.all()
    serializer_class = CourseSerializer
    pagination_class = CoursePaginator

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [IsAuthenticated()]
        if self.action == "create":
            return [IsAuthenticated(), ~IsModer]
        if self.action == "destroy":
            return [IsAuthenticated(), IsOwner]
        if self.action in ("update", "partial_update"):
            return [IsAuthenticated(), IsModer | IsOwner]
        return super().get_permissions()

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)

    def perform_update(self, serializer):
        instance = serializer.save()  # обновление уже прошло успешно
        # Вызов задачи согласно документации Celery — асинхронно через .delay()
        send_course_update_email.delay(instance.id)


class LessonCreateAPIView(generics.CreateAPIView):
    queryset = Lesson.objects.all()
    serializer_class = LessonSerializer
    permission_classes = [IsAuthenticated, ~IsModer]

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)


class LessonListAPIView(generics.ListAPIView):
    queryset = Lesson.objects.all()
    serializer_class = LessonSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = LessonPaginator


class LessonRetrieveAPIView(generics.RetrieveAPIView):
    queryset = Lesson.objects.all()
    serializer_class = LessonSerializer
    permission_classes = [IsAuthenticated]


class LessonUpdateAPIView(generics.UpdateAPIView):
    queryset = Lesson.objects.all()
    serializer_class = LessonSerializer
    permission_classes = [IsAuthenticated, IsModer | IsOwner]


class LessonDestroyAPIView(generics.DestroyAPIView):
    queryset = Lesson.objects.all()
    serializer_class = LessonSerializer
    permission_classes = [IsAuthenticated, IsOwner]


class SubscriptionAPIView(APIView):
    """Переключатель подписки: POST добавляет, повторный POST удаляет."""

    @extend_schema(
        request={
            "application/json": {
                "type": "object",
                "properties": {"course_id": {"type": "integer"}},
                "example": {"course_id": 1},
            }
        },
        responses={
            200: {"type": "object", "properties": {"message": {"type": "string"}}},
            404: {"description": "Курс не найден"},
        },
    )
    def post(self, request, *args, **kwargs):
        user = request.user
        course_id = request.data.get("course_id")
        course_item = get_object_or_404(Course, pk=course_id)

        subs_item = Subscription.objects.filter(user=user, course=course_item)

        if subs_item.exists():
            subs_item.delete()
            message = "подписка удалена"
        else:
            Subscription.objects.create(user=user, course=course_item)
            message = "подписка добавлена"

        return Response({"message": message})


class PaymentCreateAPIView(generics.CreateAPIView):
    """Создание платежа: продукт, цена и сессия в Stripe, возврат ссылки на оплату."""

    queryset = Payment.objects.all()
    serializer_class = PaymentSerializer

    @extend_schema(
        request={
            "application/json": {
                "type": "object",
                "properties": {"course_id": {"type": "integer"}},
                "example": {"course_id": 1},
            }
        },
        responses={
            201: PaymentSerializer,
            400: {"description": "Ошибка валидации или ошибка Stripe"},
            404: {"description": "Курс не найден"},
        },
    )
    def post(self, request, *args, **kwargs):
        course_id = request.data.get("course_id")
        if not course_id:
            return Response(
                {"error": "Не передан course_id"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        course = get_object_or_404(Course, pk=course_id)

        # Порядок строго по заданию: продукт → цена → сессия.
        try:
            product_id = services.create_stripe_product(course)
            price_id = services.create_stripe_price(course, product_id)
            session = services.create_stripe_checkout_session(
                price_id,
                success_url="http://127.0.0.1:8000/api/payments/success/",
                cancel_url="http://127.0.0.1:8000/api/payments/cancel/",
            )
        except services.StripeError as e:
            return Response(
                {"error": str(e)},
                status=status.HTTP_400_BAD_REQUEST,
            )

        payment = Payment.objects.create(
            user=request.user,
            paid_course=course,
            amount=course.price,
            payment_method="stripe",
            stripe_product_id=product_id,
            stripe_price_id=price_id,
            stripe_session_id=session["session_id"],
            payment_link=session["payment_url"],
            status="pending",
        )

        serializer = self.get_serializer(payment)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class PaymentStatusAPIView(APIView):
    """Статус платежа: обращается к Stripe по id сессии и синхронизирует модель."""

    @extend_schema(
        parameters=[OpenApiParameter("pk", int, OpenApiParameter.PATH)],
        responses={
            200: {
                "type": "object",
                "properties": {
                    "payment_id": {"type": "integer"},
                    "status": {"type": "string"},
                    "stripe_payment_status": {"type": "string"},
                    "payment_link": {"type": "string"},
                },
            },
            404: {"description": "Платёж не найден"},
        },
    )
    def get(self, request, pk, *args, **kwargs):
        payment = get_object_or_404(Payment, pk=pk, user=request.user)

        try:
            session = services.retrieve_stripe_session(payment.stripe_session_id)
        except services.StripeError as e:
            return Response(
                {"error": str(e)},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if session["payment_status"] == "paid":
            payment.status = "paid"
        elif session["status"] == "expired":
            payment.status = "failed"
        else:
            payment.status = "pending"
        payment.save()

        return Response({
            "payment_id": payment.pk,
            "status": payment.status,
            "stripe_payment_status": session["payment_status"],
            "payment_link": payment.payment_link,
        })