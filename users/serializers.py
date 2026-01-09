from rest_framework import serializers
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password

User = get_user_model()


class UserRegistrationSerializer(serializers.ModelSerializer):
    """Сериализатор для регистрации пользователя"""
    password = serializers.CharField(write_only=True, validators=[validate_password])
    password_confirm = serializers.CharField(write_only=True, required=False)
    password_confirmation = serializers.CharField(write_only=True, required=False)
    
    class Meta:
        model = User
        fields = ('email', 'first_name', 'last_name', 'patronymic', 'password', 
                  'password_confirm', 'password_confirmation')
        extra_kwargs = {
            'email': {'required': True},
            'first_name': {'required': True},
            'last_name': {'required': True},
        }
    
    def validate(self, attrs):
        """Проверяет совпадение паролей"""
        # Поддерживаем оба варианта названия поля
        password_confirm = attrs.get('password_confirm') or attrs.get('password_confirmation')
        
        if not password_confirm:
            raise serializers.ValidationError({
                'password_confirm': 'Поле подтверждения пароля обязательно'
            })
        
        if attrs['password'] != password_confirm:
            raise serializers.ValidationError({
                'password_confirm': 'Пароли не совпадают'
            })
        
        # Удаляем оба варианта из validated_data
        attrs.pop('password_confirm', None)
        attrs.pop('password_confirmation', None)
        
        return attrs
    
    def create(self, validated_data):
        """Создает нового пользователя"""
        password = validated_data.pop('password')
        user = User.objects.create_user(password=password, **validated_data)
        return user


class UserProfileSerializer(serializers.ModelSerializer):
    """Сериализатор для профиля пользователя"""
    
    class Meta:
        model = User
        fields = ('id', 'email', 'first_name', 'last_name', 'patronymic', 
                  'date_joined', 'is_active')
        read_only_fields = ('id', 'email', 'date_joined', 'is_active')


class UserUpdateSerializer(serializers.ModelSerializer):
    """Сериализатор для обновления профиля пользователя"""
    
    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'patronymic')


class UserListSerializer(serializers.ModelSerializer):
    """Сериализатор для списка пользователей (для админа)"""
    
    class Meta:
        model = User
        fields = ('id', 'email', 'first_name', 'last_name', 'patronymic', 
                  'is_active', 'date_joined')
