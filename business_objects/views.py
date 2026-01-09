from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from .decorators import require_permission

# Mock данные для демонстрации
MOCK_PRODUCTS = [
    {'id': 1, 'name': 'Ноутбук', 'price': 50000, 'category': 'Электроника'},
    {'id': 2, 'name': 'Смартфон', 'price': 30000, 'category': 'Электроника'},
    {'id': 3, 'name': 'Стол', 'price': 5000, 'category': 'Мебель'},
    {'id': 4, 'name': 'Стул', 'price': 2000, 'category': 'Мебель'},
]

MOCK_ORDERS = [
    {'id': 1, 'user_id': 1, 'total': 50000, 'status': 'completed', 'created_at': '2024-01-15'},
    {'id': 2, 'user_id': 2, 'total': 30000, 'status': 'pending', 'created_at': '2024-01-16'},
    {'id': 3, 'user_id': 1, 'total': 7000, 'status': 'processing', 'created_at': '2024-01-17'},
]

MOCK_CUSTOMERS = [
    {'id': 1, 'name': 'Иван Иванов', 'email': 'ivan@example.com', 'phone': '+79001234567'},
    {'id': 2, 'name': 'Петр Петров', 'email': 'petr@example.com', 'phone': '+79007654321'},
    {'id': 3, 'name': 'Мария Сидорова', 'email': 'maria@example.com', 'phone': '+79001112233'},
]


class ProductViewSet(viewsets.ViewSet):
    """Mock ViewSet для продуктов"""
    permission_classes = [IsAuthenticated]
    
    @require_permission('products', 'read')
    def list(self, request):
        """Получение списка продуктов"""
        return Response({
            'count': len(MOCK_PRODUCTS),
            'results': MOCK_PRODUCTS
        })
    
    @require_permission('products', 'read')
    def retrieve(self, request, pk=None):
        """Получение одного продукта"""
        try:
            product = next(p for p in MOCK_PRODUCTS if p['id'] == int(pk))
            return Response(product)
        except (StopIteration, ValueError):
            return Response(
                {'error': 'Продукт не найден'},
                status=status.HTTP_404_NOT_FOUND
            )
    
    @require_permission('products', 'create')
    def create(self, request):
        """Создание продукта (mock)"""
        new_id = max(p['id'] for p in MOCK_PRODUCTS) + 1
        product = {
            'id': new_id,
            'name': request.data.get('name', ''),
            'price': request.data.get('price', 0),
            'category': request.data.get('category', '')
        }
        MOCK_PRODUCTS.append(product)
        return Response(product, status=status.HTTP_201_CREATED)
    
    @require_permission('products', 'update')
    def update(self, request, pk=None):
        """Обновление продукта (mock)"""
        try:
            product = next(p for p in MOCK_PRODUCTS if p['id'] == int(pk))
            product.update({
                'name': request.data.get('name', product['name']),
                'price': request.data.get('price', product['price']),
                'category': request.data.get('category', product['category'])
            })
            return Response(product)
        except (StopIteration, ValueError):
            return Response(
                {'error': 'Продукт не найден'},
                status=status.HTTP_404_NOT_FOUND
            )
    
    @require_permission('products', 'delete')
    def destroy(self, request, pk=None):
        """Удаление продукта (mock)"""
        try:
            product = next(p for p in MOCK_PRODUCTS if p['id'] == int(pk))
            MOCK_PRODUCTS.remove(product)
            return Response(status=status.HTTP_204_NO_CONTENT)
        except (StopIteration, ValueError):
            return Response(
                {'error': 'Продукт не найден'},
                status=status.HTTP_404_NOT_FOUND
            )


class OrderViewSet(viewsets.ViewSet):
    """Mock ViewSet для заказов"""
    permission_classes = [IsAuthenticated]
    
    @require_permission('orders', 'read')
    def list(self, request):
        """Получение списка заказов"""
        return Response({
            'count': len(MOCK_ORDERS),
            'results': MOCK_ORDERS
        })
    
    @require_permission('orders', 'read')
    def retrieve(self, request, pk=None):
        """Получение одного заказа"""
        try:
            order = next(o for o in MOCK_ORDERS if o['id'] == int(pk))
            return Response(order)
        except (StopIteration, ValueError):
            return Response(
                {'error': 'Заказ не найден'},
                status=status.HTTP_404_NOT_FOUND
            )
    
    @require_permission('orders', 'create')
    def create(self, request):
        """Создание заказа (mock)"""
        new_id = max(o['id'] for o in MOCK_ORDERS) + 1
        order = {
            'id': new_id,
            'user_id': request.data.get('user_id', request.user.id),
            'total': request.data.get('total', 0),
            'status': request.data.get('status', 'pending'),
            'created_at': request.data.get('created_at', '2024-01-18')
        }
        MOCK_ORDERS.append(order)
        return Response(order, status=status.HTTP_201_CREATED)
    
    @require_permission('orders', 'update')
    def update(self, request, pk=None):
        """Обновление заказа (mock)"""
        try:
            order = next(o for o in MOCK_ORDERS if o['id'] == int(pk))
            order.update({
                'status': request.data.get('status', order['status']),
                'total': request.data.get('total', order['total'])
            })
            return Response(order)
        except (StopIteration, ValueError):
            return Response(
                {'error': 'Заказ не найден'},
                status=status.HTTP_404_NOT_FOUND
            )


class CustomerViewSet(viewsets.ViewSet):
    """Mock ViewSet для клиентов"""
    permission_classes = [IsAuthenticated]
    
    @require_permission('customers', 'read')
    def list(self, request):
        """Получение списка клиентов"""
        return Response({
            'count': len(MOCK_CUSTOMERS),
            'results': MOCK_CUSTOMERS
        })
    
    @require_permission('customers', 'read')
    def retrieve(self, request, pk=None):
        """Получение одного клиента"""
        try:
            customer = next(c for c in MOCK_CUSTOMERS if c['id'] == int(pk))
            return Response(customer)
        except (StopIteration, ValueError):
            return Response(
                {'error': 'Клиент не найден'},
                status=status.HTTP_404_NOT_FOUND
            )
    
    @require_permission('customers', 'create')
    def create(self, request):
        """Создание клиента (mock)"""
        new_id = max(c['id'] for c in MOCK_CUSTOMERS) + 1
        customer = {
            'id': new_id,
            'name': request.data.get('name', ''),
            'email': request.data.get('email', ''),
            'phone': request.data.get('phone', '')
        }
        MOCK_CUSTOMERS.append(customer)
        return Response(customer, status=status.HTTP_201_CREATED)
    
    @require_permission('customers', 'update')
    def update(self, request, pk=None):
        """Обновление клиента (mock)"""
        try:
            customer = next(c for c in MOCK_CUSTOMERS if c['id'] == int(pk))
            customer.update({
                'name': request.data.get('name', customer['name']),
                'email': request.data.get('email', customer['email']),
                'phone': request.data.get('phone', customer['phone'])
            })
            return Response(customer)
        except (StopIteration, ValueError):
            return Response(
                {'error': 'Клиент не найден'},
                status=status.HTTP_404_NOT_FOUND
            )
