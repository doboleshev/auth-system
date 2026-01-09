from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from django.contrib.auth import login, logout
from django.contrib.auth import get_user_model
from .serializers import (
    UserRegistrationSerializer,
    UserProfileSerializer,
    UserUpdateSerializer,
    UserListSerializer
)

User = get_user_model()


class AuthViewSet(viewsets.ViewSet):
    """ViewSet для аутентификации и управления пользователем"""
    
    # По умолчанию разрешаем доступ для просмотра доступных действий
    permission_classes = [AllowAny]
    
    def list(self, request):
        """Показывает доступные действия API аутентификации"""
        return Response({
            'message': 'API аутентификации и управления пользователем',
            'available_actions': {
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
        })
    
    @action(detail=False, methods=['get', 'post'], permission_classes=[AllowAny])
    def register(self, request):
        """Регистрация нового пользователя"""
        if request.method == 'GET':
            return Response({
                'endpoint': '/api/auth/register/',
                'method': 'POST',
                'description': 'Регистрация нового пользователя',
                'required_fields': {
                    'email': 'string (обязательно)',
                    'password': 'string (обязательно)',
                    'password_confirmation': 'string (обязательно, должен совпадать с password) - можно использовать password_confirm',
                    'first_name': 'string (обязательно)',
                    'last_name': 'string (обязательно)',
                    'patronymic': 'string (опционально)'
                },
                'example': {
                    'email': 'user@example.com',
                    'password': 'securepassword123',
                    'password_confirmation': 'securepassword123',
                    'first_name': 'Иван',
                    'last_name': 'Иванов',
                    'patronymic': 'Иванович'
                },
                'note': 'Поддерживаются оба варианта: password_confirmation и password_confirm'
            })
        
        serializer = UserRegistrationSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            login(request, user)
            return Response(
                UserProfileSerializer(user).data,
                status=status.HTTP_201_CREATED
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['get', 'post'], permission_classes=[AllowAny])
    def login(self, request):
        """Вход в систему"""
        if request.method == 'GET':
            return Response({
                'endpoint': '/api/auth/login/',
                'method': 'POST',
                'description': 'Вход в систему',
                'required_fields': {
                    'email': 'string (обязательно)',
                    'password': 'string (обязательно)'
                },
                'example': {
                    'email': 'user@example.com',
                    'password': 'securepassword123'
                },
                'response': {
                    'success': 'Возвращает данные пользователя при успешном входе',
                    'error': 'Возвращает ошибку при неверных учетных данных'
                }
            })
        
        email = request.data.get('email')
        password = request.data.get('password')
        
        if not email or not password:
            return Response(
                {'error': 'Email и пароль обязательны'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            return Response(
                {'error': 'Неверный email или пароль'},
                status=status.HTTP_401_UNAUTHORIZED
            )
        
        if not user.is_active:
            return Response(
                {'error': 'Аккаунт деактивирован'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        if not user.check_password(password):
            return Response(
                {'error': 'Неверный email или пароль'},
                status=status.HTTP_401_UNAUTHORIZED
            )
        
        login(request, user)
        return Response(
            UserProfileSerializer(user).data,
            status=status.HTTP_200_OK
        )
    
    @action(detail=False, methods=['post'], permission_classes=[IsAuthenticated])
    def logout(self, request):
        """Выход из системы"""
        logout(request)
        return Response({'message': 'Вы успешно вышли из системы'}, status=status.HTTP_200_OK)
    
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def profile(self, request):
        """Получение профиля текущего пользователя"""
        return Response(UserProfileSerializer(request.user).data)
    
    @action(detail=False, methods=['get', 'put', 'patch'], permission_classes=[IsAuthenticated])
    def update_profile(self, request):
        """Обновление профиля пользователя"""
        if request.method == 'GET':
            return Response({
                'endpoint': '/api/auth/update_profile/',
                'method': 'PUT, PATCH',
                'description': 'Обновление профиля пользователя',
                'requires_auth': True,
                'available_fields': {
                    'first_name': 'string (опционально)',
                    'last_name': 'string (опционально)',
                    'patronymic': 'string (опционально)'
                },
                'example': {
                    'first_name': 'Петр',
                    'last_name': 'Петров',
                    'patronymic': 'Петрович'
                },
                'current_profile': UserProfileSerializer(request.user).data
            })
        
        serializer = UserUpdateSerializer(
            request.user,
            data=request.data,
            partial=True
        )
        if serializer.is_valid():
            serializer.save()
            return Response(UserProfileSerializer(request.user).data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['delete'], permission_classes=[IsAuthenticated])
    def delete_account(self, request):
        """Мягкое удаление аккаунта"""
        user = request.user
        user.soft_delete()
        logout(request)
        return Response(
            {'message': 'Аккаунт успешно удален'},
            status=status.HTTP_200_OK
        )
