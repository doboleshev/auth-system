# Система аутентификации и авторизации

Backend-приложение с собственной системой аутентификации и авторизации на основе Django REST Framework и PostgreSQL.

## Описание системы разграничения прав доступа

### Концепция

Система использует модель **RBAC (Role-Based Access Control)** с расширенными возможностями. Доступ к ресурсам контролируется через связь:
- **Пользователь** → **Роль** → **Разрешение** → **Ресурс + Действие**

### Схема базы данных

#### 1. Таблица `users` (Пользователи)
Хранит информацию о пользователях системы.

**Поля:**
- `id` - первичный ключ
- `email` - email пользователя (уникальный, используется для входа)
- `first_name` - имя
- `last_name` - фамилия
- `patronymic` - отчество (опционально)
- `password` - хеш пароля
- `is_active` - флаг активности (False при мягком удалении)
- `is_staff` - флаг сотрудника
- `is_superuser` - флаг суперпользователя
- `date_joined` - дата регистрации
- `updated_at` - дата последнего обновления
- `last_login` - дата последнего входа

#### 2. Таблица `resources` (Ресурсы)
Определяет объекты системы, к которым может быть ограничен доступ.

**Поля:**
- `id` - первичный ключ
- `name` - название ресурса (уникальное)
- `code` - код ресурса (уникальный, используется в коде)
- `description` - описание ресурса
- `created_at` - дата создания
- `updated_at` - дата обновления

**Примеры ресурсов:**
- `products` - продукты
- `orders` - заказы
- `customers` - клиенты
- `access_control` - управление доступом

#### 3. Таблица `actions` (Действия)
Определяет операции, которые можно выполнить над ресурсами.

**Поля:**
- `id` - первичный ключ
- `name` - название действия (уникальное)
- `code` - код действия (уникальный, используется в коде)
- `description` - описание действия
- `created_at` - дата создания

**Примеры действий:**
- `read` - чтение/просмотр
- `create` - создание
- `update` - обновление
- `delete` - удаление

#### 4. Таблица `roles` (Роли)
Группирует набор разрешений для назначения пользователям.

**Поля:**
- `id` - первичный ключ
- `name` - название роли (уникальное)
- `code` - код роли (уникальный)
- `description` - описание роли
- `is_system` - флаг системной роли (нельзя удалить)
- `created_at` - дата создания
- `updated_at` - дата обновления

**Примеры ролей:**
- `admin` - администратор (полный доступ)
- `manager` - менеджер (управление заказами и клиентами)
- `viewer` - просмотрщик (только чтение)

#### 5. Таблица `permissions` (Разрешения)
Связывает роли с ресурсами и действиями. Определяет, какое действие может выполнить роль над ресурсом.

**Поля:**
- `id` - первичный ключ
- `role_id` - внешний ключ на `roles`
- `resource_id` - внешний ключ на `resources`
- `action_id` - внешний ключ на `actions`
- `created_at` - дата создания

**Уникальное ограничение:** комбинация `(role, resource, action)` должна быть уникальной.

#### 6. Таблица `user_roles` (Роли пользователей)
Связывает пользователей с ролями. Пользователь может иметь несколько ролей.

**Поля:**
- `id` - первичный ключ
- `user_id` - внешний ключ на `users`
- `role_id` - внешний ключ на `roles`
- `assigned_at` - дата назначения роли
- `assigned_by_id` - внешний ключ на `users` (кто назначил роль)

**Уникальное ограничение:** комбинация `(user, role)` должна быть уникальной.

### Логика проверки доступа

1. **Аутентификация:** Пользователь должен быть залогинен (проверяется через сессии Django).

2. **Суперпользователь:** Если пользователь является суперпользователем (`is_superuser=True`), ему предоставляется полный доступ ко всем ресурсам.

3. **Проверка разрешений:**
   - Извлекается код ресурса и действия из view (через декоратор `@require_permission`)
   - Находятся все роли пользователя из таблицы `user_roles`
   - Проверяется наличие разрешения в таблице `permissions` для комбинации:
     - Роль пользователя
     - Запрашиваемый ресурс
     - Запрашиваемое действие

4. **Результат:**
   - Если пользователь не аутентифицирован → **401 Unauthorized**
   - Если пользователь аутентифицирован, но нет разрешения → **403 Forbidden**
   - Если разрешение найдено → запрос обрабатывается

## Установка и запуск

### Требования
- Python 3.8+
- PostgreSQL 12+

### Установка зависимостей

```bash
pip install -r requirements.txt
```

### Настройка базы данных

1. Создайте базу данных PostgreSQL:
```bash
python create_db.py
```

2. Создайте файл `.env` в корне проекта (скопируйте из `.env.example`):
```
SECRET_KEY=your-secret-key-here
DEBUG=True
DB_NAME=auth_system
DB_USER=postgres
DB_PASSWORD=postgres
DB_HOST=localhost
DB_PORT=5432
```

### Применение миграций

```bash
python manage.py makemigrations
python manage.py migrate
```

### Создание суперпользователя

```bash
python manage.py createsuperuser
```

### Загрузка тестовых данных

```bash
python manage.py load_initial_data
```

### Запуск сервера

```bash
python manage.py runserver
```

## API Endpoints

### Аутентификация (`/api/auth/`)

- `POST /api/auth/register/` - Регистрация нового пользователя
- `POST /api/auth/login/` - Вход в систему
- `POST /api/auth/logout/` - Выход из системы
- `GET /api/auth/profile/` - Получение профиля текущего пользователя
- `PUT/PATCH /api/auth/update_profile/` - Обновление профиля
- `DELETE /api/auth/delete_account/` - Мягкое удаление аккаунта

### Управление доступом (`/api/access/`) - только для администраторов

- `GET /api/access/resources/` - Список ресурсов
- `POST /api/access/resources/` - Создание ресурса
- `GET /api/access/actions/` - Список действий
- `POST /api/access/actions/` - Создание действия
- `GET /api/access/roles/` - Список ролей
- `POST /api/access/roles/` - Создание роли
- `GET /api/access/permissions/` - Список разрешений
- `POST /api/access/permissions/` - Создание разрешения
- `GET /api/access/user-roles/` - Список ролей пользователей
- `POST /api/access/user-roles/` - Назначение роли пользователю

### Бизнес-объекты (`/api/business/`)

- `GET /api/business/products/` - Список продуктов (требует разрешение `products.read`)
- `POST /api/business/products/` - Создание продукта (требует разрешение `products.create`)
- `GET /api/business/orders/` - Список заказов (требует разрешение `orders.read`)
- `POST /api/business/orders/` - Создание заказа (требует разрешение `orders.create`)
- `GET /api/business/customers/` - Список клиентов (требует разрешение `customers.read`)
- `POST /api/business/customers/` - Создание клиента (требует разрешение `customers.create`)

## Тестовые данные

После выполнения команды `python manage.py load_initial_data` будут созданы:

1. **Ресурсы:** products, orders, customers, access_control
2. **Действия:** read, create, update, delete
3. **Роли:** admin, manager, viewer
4. **Разрешения:** настроены для каждой роли
5. **Тестовые пользователи:**
   - admin@example.com (роль: admin) - пароль: testpass123
   - manager@example.com (роль: manager) - пароль: testpass123
   - viewer@example.com (роль: viewer) - пароль: testpass123

## Примеры использования

### Регистрация пользователя

```bash
curl -X POST http://localhost:8000/api/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "first_name": "Иван",
    "last_name": "Иванов",
    "patronymic": "Петрович",
    "password": "securepassword123",
    "password_confirm": "securepassword123"
  }'
```

### Вход в систему

```bash
curl -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -c cookies.txt \
  -d '{
    "email": "user@example.com",
    "password": "securepassword123"
  }'
```

### Получение списка продуктов (требует авторизации и разрешения)

```bash
curl -X GET http://localhost:8000/api/business/products/ \
  -b cookies.txt
```
