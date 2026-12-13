from django.contrib.auth import get_user_model
from rest_framework import generics, permissions, status
from rest_framework.response import Response

from users.serializers import UserRegisterSerializer, UserSerializer

User = get_user_model()


class UserRegisterAPIView(generics.CreateAPIView):
    """Регистрация нового пользователя по email и паролю."""

    serializer_class = UserRegisterSerializer
    permission_classes = [permissions.AllowAny]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response(
            {"message": "Пользователь успешно создан", "user_id": user.id},
            status=status.HTTP_201_CREATED,
        )


class UserProfileAPIView(generics.RetrieveUpdateAPIView):
    """Профиль текущего пользователя."""

    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user