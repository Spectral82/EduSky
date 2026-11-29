from django.urls import path
from rest_framework.routers import DefaultRouter

from users.views import PaymentListAPIView, UserViewSet

router = DefaultRouter()
router.register(r"", UserViewSet, basename="users")

urlpatterns = [
    path("payments/", PaymentListAPIView.as_view(), name="payment-list"),
] + router.urls