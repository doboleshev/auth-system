from functools import wraps
from rest_framework.response import Response
from rest_framework import status


def require_permission(resource_code, action_code):
    """
    Декоратор для проверки прав доступа к ресурсу.
    
    Использование:
    @require_permission('products', 'read')
    def my_view(request):
        ...
    """
    def decorator(view_func):
        # Сохраняем коды ресурса и действия в атрибутах функции
        view_func.resource_code = resource_code
        view_func.action_code = action_code
        
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            # Проверка выполняется в middleware
            return view_func(request, *args, **kwargs)
        
        return wrapper
    return decorator
