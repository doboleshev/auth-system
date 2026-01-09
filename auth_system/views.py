"""
Корневой view для отображения информации об API
"""
from django.http import JsonResponse
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny


@api_view(['GET'])
@permission_classes([AllowAny])
def api_root(request):
    """Корневой эндпоинт с информацией об API"""
    return JsonResponse({
        'message': 'Добро пожаловать в API системы аутентификации и авторизации',
        'version': '1.0',
        'endpoints': {
            'authentication': {
                'base_url': '/api/auth/',
                'endpoints': {
                    'register': {
                        'url': '/api/auth/register/',
                        'method': 'POST',
                        'description': 'Регистрация нового пользователя',
                        'requires_auth': False
                    },
                    'login': {
                        'url': '/api/auth/login/',
                        'method': 'POST',
                        'description': 'Вход в систему',
                        'requires_auth': False
                    },
                    'logout': {
                        'url': '/api/auth/logout/',
                        'method': 'POST',
                        'description': 'Выход из системы',
                        'requires_auth': True
                    },
                    'profile': {
                        'url': '/api/auth/profile/',
                        'method': 'GET',
                        'description': 'Получение профиля текущего пользователя',
                        'requires_auth': True
                    },
                    'update_profile': {
                        'url': '/api/auth/update_profile/',
                        'method': 'PUT, PATCH',
                        'description': 'Обновление профиля пользователя',
                        'requires_auth': True
                    },
                    'delete_account': {
                        'url': '/api/auth/delete_account/',
                        'method': 'DELETE',
                        'description': 'Мягкое удаление аккаунта',
                        'requires_auth': True
                    }
                }
            },
            'access_control': {
                'base_url': '/api/access/',
                'description': 'Управление системой доступа (требует прав администратора)',
                'requires_auth': True
            },
            'business_objects': {
                'base_url': '/api/business/',
                'description': 'Бизнес-объекты (продукты, заказы, клиенты)',
                'requires_auth': True
            },
            'admin': {
                'base_url': '/admin/',
                'description': 'Административная панель Django',
                'requires_auth': True
            }
        },
        'documentation': 'См. README.md для подробной документации'
    })
