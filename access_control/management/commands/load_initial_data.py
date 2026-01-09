from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from access_control.models import Resource, Action, Role, Permission, UserRole

User = get_user_model()


class Command(BaseCommand):
    help = 'Загружает начальные данные для системы разграничения доступа'

    def handle(self, *args, **options):
        self.stdout.write('Создание ресурсов...')
        resources = self.create_resources()
        
        self.stdout.write('Создание действий...')
        actions = self.create_actions()
        
        self.stdout.write('Создание ролей...')
        roles = self.create_roles()
        
        self.stdout.write('Создание разрешений...')
        self.create_permissions(resources, actions, roles)
        
        self.stdout.write('Создание тестовых пользователей...')
        users = self.create_test_users()
        
        self.stdout.write('Назначение ролей пользователям...')
        self.assign_roles_to_users(users, roles)
        
        self.stdout.write(self.style.SUCCESS('Начальные данные успешно загружены!'))

    def create_resources(self):
        resources_data = [
            {'name': 'Продукты', 'code': 'products', 'description': 'Управление продуктами'},
            {'name': 'Заказы', 'code': 'orders', 'description': 'Управление заказами'},
            {'name': 'Клиенты', 'code': 'customers', 'description': 'Управление клиентами'},
            {'name': 'Управление доступом', 'code': 'access_control', 'description': 'Управление системой доступа'},
        ]
        
        resources = {}
        for data in resources_data:
            resource, created = Resource.objects.get_or_create(
                code=data['code'],
                defaults=data
            )
            resources[data['code']] = resource
            if created:
                self.stdout.write(f'  Создан ресурс: {resource.name}')
        
        return resources

    def create_actions(self):
        actions_data = [
            {'name': 'Чтение', 'code': 'read', 'description': 'Просмотр/чтение данных'},
            {'name': 'Создание', 'code': 'create', 'description': 'Создание новых записей'},
            {'name': 'Обновление', 'code': 'update', 'description': 'Изменение существующих записей'},
            {'name': 'Удаление', 'code': 'delete', 'description': 'Удаление записей'},
        ]
        
        actions = {}
        for data in actions_data:
            action, created = Action.objects.get_or_create(
                code=data['code'],
                defaults=data
            )
            actions[data['code']] = action
            if created:
                self.stdout.write(f'  Создано действие: {action.name}')
        
        return actions

    def create_roles(self):
        roles_data = [
            {'name': 'Администратор', 'code': 'admin', 'description': 'Полный доступ ко всем ресурсам', 'is_system': True},
            {'name': 'Менеджер', 'code': 'manager', 'description': 'Управление заказами и клиентами', 'is_system': False},
            {'name': 'Просмотрщик', 'code': 'viewer', 'description': 'Только чтение всех ресурсов', 'is_system': False},
        ]
        
        roles = {}
        for data in roles_data:
            role, created = Role.objects.get_or_create(
                code=data['code'],
                defaults=data
            )
            roles[data['code']] = role
            if created:
                self.stdout.write(f'  Создана роль: {role.name}')
        
        return roles

    def create_permissions(self, resources, actions, roles):
        # Администратор имеет все права на все ресурсы
        admin_role = roles['admin']
        for resource in resources.values():
            for action in actions.values():
                Permission.objects.get_or_create(
                    role=admin_role,
                    resource=resource,
                    action=action
                )
        
        # Менеджер имеет права на orders и customers
        manager_role = roles['manager']
        manager_resources = ['orders', 'customers']
        manager_actions = ['read', 'create', 'update']
        
        for resource_code in manager_resources:
            for action_code in manager_actions:
                Permission.objects.get_or_create(
                    role=manager_role,
                    resource=resources[resource_code],
                    action=actions[action_code]
                )
        
        # Просмотрщик имеет только права на чтение всех ресурсов
        viewer_role = roles['viewer']
        for resource in resources.values():
            Permission.objects.get_or_create(
                role=viewer_role,
                resource=resource,
                action=actions['read']
            )
        
        self.stdout.write('  Разрешения созданы')

    def create_test_users(self):
        users_data = [
            {'email': 'admin@example.com', 'first_name': 'Админ', 'last_name': 'Админов', 'role_code': 'admin'},
            {'email': 'manager@example.com', 'first_name': 'Менеджер', 'last_name': 'Менеджеров', 'role_code': 'manager'},
            {'email': 'viewer@example.com', 'first_name': 'Просмотрщик', 'last_name': 'Просмотрщиков', 'role_code': 'viewer'},
        ]
        
        users = {}
        for data in users_data:
            role_code = data.pop('role_code')
            user, created = User.objects.get_or_create(
                email=data['email'],
                defaults=data
            )
            if created:
                user.set_password('testpass123')
                user.save()
                self.stdout.write(f'  Создан пользователь: {user.email} (пароль: testpass123)')
            users[role_code] = user
        
        return users

    def assign_roles_to_users(self, users, roles):
        for role_code, user in users.items():
            role = roles[role_code]
            UserRole.objects.get_or_create(
                user=user,
                role=role,
                defaults={'assigned_by': user}
            )
            self.stdout.write(f'  Назначена роль {role.name} пользователю {user.email}')
