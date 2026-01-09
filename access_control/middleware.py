from django.http import JsonResponse
from django.utils.deprecation import MiddlewareMixin
from rest_framework import status


class AuthorizationMiddleware(MiddlewareMixin):
    """
    Middleware для проверки прав доступа к ресурсам.
    Проверяет, имеет ли пользователь право выполнить действие над ресурсом.
    """
    
    # Пути, которые не требуют авторизации
    EXEMPT_PATHS = [
        '/api/auth/',           # Базовый URL для просмотра доступных действий
        '/api/auth/register/',  # Регистрация
        '/api/auth/login/',     # Вход
        '/admin/login',         # Вход в админку
        '/admin/logout',        # Выход из админки
    ]
    
    # Префиксы путей, которые полностью исключены из проверки
    EXEMPT_PREFIXES = [
        '/admin/',     # Админ-панель
    ]
    
    def process_view(self, request, view_func, view_args, view_kwargs):
        """Обрабатывает запрос перед вызовом view"""
        
        # Пропускаем проверку для exempt путей (точное совпадение или начало пути)
        path = request.path.rstrip('/')  # Убираем завершающий слэш для сравнения
        for exempt_path in self.EXEMPT_PATHS:
            exempt = exempt_path.rstrip('/')
            if path == exempt or path.startswith(exempt + '/'):
                return None
        
        # Пропускаем проверку для exempt префиксов
        if any(request.path.startswith(prefix) for prefix in self.EXEMPT_PREFIXES):
            return None
        
        # Пропускаем проверку для анонимных пользователей (DRF сам вернет 401)
        if not request.user.is_authenticated:
            return None
        
        # Пропускаем проверку для суперпользователей
        if request.user.is_superuser:
            return None
        
        # Получаем информацию о ресурсе и действии из view
        resource_code = getattr(view_func, 'resource_code', None)
        action_code = getattr(view_func, 'action_code', None)
        
        # Если view не имеет атрибутов ресурса/действия, пропускаем проверку
        if not resource_code or not action_code:
            return None
        
        # Проверяем права доступа
        if not self._check_permission(request.user, resource_code, action_code):
            return JsonResponse(
                {'detail': 'У вас недостаточно прав для выполнения данного действия.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        return None
    
    def _check_permission(self, user, resource_code, action_code):
        """Проверяет, имеет ли пользователь разрешение на действие над ресурсом"""
        from .models import UserRole, Permission, Resource, Action
        
        try:
            resource = Resource.objects.get(code=resource_code)
            action = Action.objects.get(code=action_code)
        except (Resource.DoesNotExist, Action.DoesNotExist):
            return False
        
        # Получаем все роли пользователя
        user_roles = UserRole.objects.filter(user=user).values_list('role', flat=True)
        
        # Проверяем, есть ли у пользователя разрешение через одну из его ролей
        return Permission.objects.filter(
            role__in=user_roles,
            resource=resource,
            action=action
        ).exists()
