from rest_framework import authentication
from django.contrib.auth import get_user_model
from django.views.decorators.csrf import csrf_exempt

User = get_user_model()


class SessionAuthentication(authentication.SessionAuthentication):
    """Кастомная аутентификация через сессии"""
    
    def authenticate(self, request):
        """Проверяет аутентификацию пользователя"""
        # Вызываем базовый метод для получения пользователя из сессии
        result = super().authenticate(request)
        
        if result is None:
            return None
        
        user, auth = result
        
        # Проверяем, что пользователь активен
        if user and not user.is_active:
            return None
        
        return (user, auth)
    
    def enforce_csrf(self, request):
        """Отключаем CSRF проверку для API"""
        # Для REST API отключаем CSRF проверку
        # В production можно использовать токены или другие методы защиты
        return
