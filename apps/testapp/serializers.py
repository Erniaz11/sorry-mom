from rest_framework import serializers
from apps.testapp.models import CustomUser
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer



# Сериализатор для отображения базовой информации о пользователе
class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomUser
        fields = ('id', 'email', 'username', 'phone', 'role', 'avatar')


# 1. Сериализатор регистрации (password + password2)
class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=6)
    password2 = serializers.CharField(write_only=True, min_length=6)

    class Meta:
        model = CustomUser
        fields = ('email', 'username', 'phone', 'role', 'password', 'password2')

    def validate(self, attrs):
        if attrs.get('password') != attrs.pop('password2', None):
            raise serializers.ValidationError({'password': 'Пароли не совпадают.'})
        return attrs

    def create(self, validated_data):
        password = validated_data.pop('password')
        return CustomUser.objects.create_user(password=password, **validated_data)


# Сериализатор для встраивания кастомных полей в payload токена
class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)

        # Зашиваем актуальные данные из твоей модели
        token['email'] = user.email
        token['role'] = user.role
        token['phone'] = user.phone
        return token


# Сериализатор для выхода (валидация refresh)
class LogoutSerializer(serializers.Serializer):
    refresh = serializers.CharField()