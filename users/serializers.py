from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers
from rest_framework.exceptions import ValidationError

from users.models import Payment, User


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = "__all__"


class UserRegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ("email", "password", "first_name", "last_name", "phone", "city", "avatar")

    def validate_email(self, value):
        """Проверка: пользователь с таким email уже существует?"""
        if User.objects.filter(email=value).exists():
            raise ValidationError("Пользователь с таким email уже зарегистрирован.")
        return value

    def validate_password(self, value):
        """Проверка пароля стандартными валидаторами Django."""
        validate_password(value)
        return value

    def create(self, validated_data):
        # пароль хешируется через set_password, а не сохраняется как есть
        return User.objects.create_user(**validated_data)


class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = "__all__"