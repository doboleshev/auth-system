from rest_framework import serializers
from .models import Resource, Action, Role, Permission, UserRole
from django.contrib.auth import get_user_model

User = get_user_model()


class ResourceSerializer(serializers.ModelSerializer):
    """Сериализатор для ресурса"""
    
    class Meta:
        model = Resource
        fields = ('id', 'name', 'code', 'description', 'created_at', 'updated_at')
        read_only_fields = ('id', 'created_at', 'updated_at')


class ActionSerializer(serializers.ModelSerializer):
    """Сериализатор для действия"""
    
    class Meta:
        model = Action
        fields = ('id', 'name', 'code', 'description', 'created_at')
        read_only_fields = ('id', 'created_at')


class RoleSerializer(serializers.ModelSerializer):
    """Сериализатор для роли"""
    
    class Meta:
        model = Role
        fields = ('id', 'name', 'code', 'description', 'is_system', 'created_at', 'updated_at')
        read_only_fields = ('id', 'created_at', 'updated_at')


class PermissionSerializer(serializers.ModelSerializer):
    """Сериализатор для разрешения"""
    role_name = serializers.CharField(source='role.name', read_only=True)
    resource_name = serializers.CharField(source='resource.name', read_only=True)
    action_name = serializers.CharField(source='action.name', read_only=True)
    
    class Meta:
        model = Permission
        fields = ('id', 'role', 'role_name', 'resource', 'resource_name', 
                  'action', 'action_name', 'created_at')
        read_only_fields = ('id', 'created_at')


class PermissionCreateSerializer(serializers.ModelSerializer):
    """Сериализатор для создания разрешения"""
    
    class Meta:
        model = Permission
        fields = ('role', 'resource', 'action')
    
    def validate(self, attrs):
        """Проверяет уникальность разрешения"""
        if Permission.objects.filter(
            role=attrs['role'],
            resource=attrs['resource'],
            action=attrs['action']
        ).exists():
            raise serializers.ValidationError('Такое разрешение уже существует')
        return attrs


class UserRoleSerializer(serializers.ModelSerializer):
    """Сериализатор для роли пользователя"""
    role_name = serializers.CharField(source='role.name', read_only=True)
    user_email = serializers.CharField(source='user.email', read_only=True)
    
    class Meta:
        model = UserRole
        fields = ('id', 'user', 'user_email', 'role', 'role_name', 
                  'assigned_at', 'assigned_by')
        read_only_fields = ('id', 'assigned_at')


class UserRoleCreateSerializer(serializers.ModelSerializer):
    """Сериализатор для создания роли пользователя"""
    
    class Meta:
        model = UserRole
        fields = ('user', 'role')
    
    def validate(self, attrs):
        """Проверяет уникальность связи пользователь-роль"""
        if UserRole.objects.filter(
            user=attrs['user'],
            role=attrs['role']
        ).exists():
            raise serializers.ValidationError('У пользователя уже есть эта роль')
        return attrs
