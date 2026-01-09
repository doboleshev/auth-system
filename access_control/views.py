from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.contrib.auth import get_user_model
from .models import Resource, Action, Role, Permission, UserRole
from .serializers import (
    ResourceSerializer,
    ActionSerializer,
    RoleSerializer,
    PermissionSerializer,
    PermissionCreateSerializer,
    UserRoleSerializer,
    UserRoleCreateSerializer
)
from .decorators import require_permission

User = get_user_model()


class IsAdminUser:
    """Проверка, что пользователь является администратором"""
    
    def has_permission(self, request, view):
        return request.user.is_authenticated and (
            request.user.is_superuser or 
            UserRole.objects.filter(
                user=request.user,
                role__code='admin'
            ).exists()
        )


class ResourceViewSet(viewsets.ModelViewSet):
    """ViewSet для управления ресурсами (только для администратора)"""
    queryset = Resource.objects.all()
    serializer_class = ResourceSerializer
    permission_classes = [IsAuthenticated, IsAdminUser]
    
    @require_permission('access_control', 'read')
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)
    
    @require_permission('access_control', 'read')
    def retrieve(self, request, *args, **kwargs):
        return super().retrieve(request, *args, **kwargs)
    
    @require_permission('access_control', 'create')
    def create(self, request, *args, **kwargs):
        return super().create(request, *args, **kwargs)
    
    @require_permission('access_control', 'update')
    def update(self, request, *args, **kwargs):
        return super().update(request, *args, **kwargs)
    
    @require_permission('access_control', 'delete')
    def destroy(self, request, *args, **kwargs):
        return super().destroy(request, *args, **kwargs)


class ActionViewSet(viewsets.ModelViewSet):
    """ViewSet для управления действиями (только для администратора)"""
    queryset = Action.objects.all()
    serializer_class = ActionSerializer
    permission_classes = [IsAuthenticated, IsAdminUser]
    
    @require_permission('access_control', 'read')
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)
    
    @require_permission('access_control', 'read')
    def retrieve(self, request, *args, **kwargs):
        return super().retrieve(request, *args, **kwargs)
    
    @require_permission('access_control', 'create')
    def create(self, request, *args, **kwargs):
        return super().create(request, *args, **kwargs)
    
    @require_permission('access_control', 'update')
    def update(self, request, *args, **kwargs):
        return super().update(request, *args, **kwargs)
    
    @require_permission('access_control', 'delete')
    def destroy(self, request, *args, **kwargs):
        return super().destroy(request, *args, **kwargs)


class RoleViewSet(viewsets.ModelViewSet):
    """ViewSet для управления ролями (только для администратора)"""
    queryset = Role.objects.all()
    serializer_class = RoleSerializer
    permission_classes = [IsAuthenticated, IsAdminUser]
    
    @require_permission('access_control', 'read')
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)
    
    @require_permission('access_control', 'read')
    def retrieve(self, request, *args, **kwargs):
        return super().retrieve(request, *args, **kwargs)
    
    @require_permission('access_control', 'create')
    def create(self, request, *args, **kwargs):
        return super().create(request, *args, **kwargs)
    
    @require_permission('access_control', 'update')
    def update(self, request, *args, **kwargs):
        return super().update(request, *args, **kwargs)
    
    @require_permission('access_control', 'delete')
    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        if instance.is_system:
            return Response(
                {'error': 'Нельзя удалить системную роль'},
                status=status.HTTP_400_BAD_REQUEST
            )
        return super().destroy(request, *args, **kwargs)


class PermissionViewSet(viewsets.ModelViewSet):
    """ViewSet для управления разрешениями (только для администратора)"""
    queryset = Permission.objects.select_related('role', 'resource', 'action').all()
    permission_classes = [IsAuthenticated, IsAdminUser]
    
    def get_serializer_class(self):
        if self.action == 'create':
            return PermissionCreateSerializer
        return PermissionSerializer
    
    @require_permission('access_control', 'read')
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)
    
    @require_permission('access_control', 'read')
    def retrieve(self, request, *args, **kwargs):
        return super().retrieve(request, *args, **kwargs)
    
    @require_permission('access_control', 'create')
    def create(self, request, *args, **kwargs):
        return super().create(request, *args, **kwargs)
    
    @require_permission('access_control', 'delete')
    def destroy(self, request, *args, **kwargs):
        return super().destroy(request, *args, **kwargs)


class UserRoleViewSet(viewsets.ModelViewSet):
    """ViewSet для управления ролями пользователей (только для администратора)"""
    queryset = UserRole.objects.select_related('user', 'role').all()
    permission_classes = [IsAuthenticated, IsAdminUser]
    
    def get_serializer_class(self):
        if self.action == 'create':
            return UserRoleCreateSerializer
        return UserRoleSerializer
    
    def perform_create(self, serializer):
        """Сохраняет, кто назначил роль"""
        serializer.save(assigned_by=self.request.user)
    
    @require_permission('access_control', 'read')
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)
    
    @require_permission('access_control', 'read')
    def retrieve(self, request, *args, **kwargs):
        return super().retrieve(request, *args, **kwargs)
    
    @require_permission('access_control', 'create')
    def create(self, request, *args, **kwargs):
        return super().create(request, *args, **kwargs)
    
    @require_permission('access_control', 'delete')
    def destroy(self, request, *args, **kwargs):
        return super().destroy(request, *args, **kwargs)
