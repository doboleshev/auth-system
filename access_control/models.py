from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()


class Resource(models.Model):
    """Модель ресурса - объект, к которому может быть ограничен доступ"""
    
    name = models.CharField(max_length=255, unique=True, verbose_name='Название ресурса')
    code = models.CharField(max_length=100, unique=True, verbose_name='Код ресурса')
    description = models.TextField(blank=True, null=True, verbose_name='Описание')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Создано')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Обновлено')
    
    class Meta:
        verbose_name = 'Ресурс'
        verbose_name_plural = 'Ресурсы'
        db_table = 'resources'
        ordering = ['name']
    
    def __str__(self):
        return f"{self.name} ({self.code})"


class Action(models.Model):
    """Модель действия - операция, которую можно выполнить над ресурсом"""
    
    name = models.CharField(max_length=255, unique=True, verbose_name='Название действия')
    code = models.CharField(max_length=100, unique=True, verbose_name='Код действия')
    description = models.TextField(blank=True, null=True, verbose_name='Описание')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Создано')
    
    class Meta:
        verbose_name = 'Действие'
        verbose_name_plural = 'Действия'
        db_table = 'actions'
        ordering = ['name']
    
    def __str__(self):
        return f"{self.name} ({self.code})"


class Role(models.Model):
    """Модель роли - набор разрешений для группы пользователей"""
    
    name = models.CharField(max_length=255, unique=True, verbose_name='Название роли')
    code = models.CharField(max_length=100, unique=True, verbose_name='Код роли')
    description = models.TextField(blank=True, null=True, verbose_name='Описание')
    is_system = models.BooleanField(default=False, verbose_name='Системная роль')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Создано')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Обновлено')
    
    class Meta:
        verbose_name = 'Роль'
        verbose_name_plural = 'Роли'
        db_table = 'roles'
        ordering = ['name']
    
    def __str__(self):
        return self.name


class Permission(models.Model):
    """Модель разрешения - связь между ролью, ресурсом и действием"""
    
    role = models.ForeignKey(Role, on_delete=models.CASCADE, related_name='permissions', verbose_name='Роль')
    resource = models.ForeignKey(Resource, on_delete=models.CASCADE, related_name='permissions', verbose_name='Ресурс')
    action = models.ForeignKey(Action, on_delete=models.CASCADE, related_name='permissions', verbose_name='Действие')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Создано')
    
    class Meta:
        verbose_name = 'Разрешение'
        verbose_name_plural = 'Разрешения'
        db_table = 'permissions'
        unique_together = [['role', 'resource', 'action']]
        ordering = ['role', 'resource', 'action']
    
    def __str__(self):
        return f"{self.role.name} -> {self.resource.name}.{self.action.name}"


class UserRole(models.Model):
    """Связь пользователя с ролью"""
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='user_roles', verbose_name='Пользователь')
    role = models.ForeignKey(Role, on_delete=models.CASCADE, related_name='user_roles', verbose_name='Роль')
    assigned_at = models.DateTimeField(auto_now_add=True, verbose_name='Назначено')
    assigned_by = models.ForeignKey(
        User, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        related_name='assigned_roles',
        verbose_name='Назначено пользователем'
    )
    
    class Meta:
        verbose_name = 'Роль пользователя'
        verbose_name_plural = 'Роли пользователей'
        db_table = 'user_roles'
        unique_together = [['user', 'role']]
        ordering = ['user', 'role']
    
    def __str__(self):
        return f"{self.user.email} - {self.role.name}"
