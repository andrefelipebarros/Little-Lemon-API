from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from .models import Cart, Category, MenuItem, Order
from .serializers import CartSerializer, CategorySerializer, MenuItemSerializer, OrderSerializer
from .permissions import IsManager
from django.contrib.auth.models import Group, User
from django.shortcuts import get_object_or_404
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework import status
from .serializers import UserSerializer
from django.utils.timezone import now
from .models import OrderItem
from rest_framework.filters import SearchFilter, OrderingFilter
from django_filters.rest_framework import DjangoFilterBackend

class CategoryView(generics.ListCreateAPIView):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer

class MenuItemsView(generics.ListCreateAPIView):
    queryset = MenuItem.objects.all()
    serializer_class = MenuItemSerializer

    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['category', 'featured']
    search_fields = ['title']
    ordering_fields = ['price', 'title']

    def get_permissions(self):
            permission_classes = []
            if self.request.method != 'GET':
                permission_classes = [IsAuthenticated, IsManager]
                
            return [permission() for permission in permission_classes]

class SingleMenuItemView(generics.RetrieveUpdateDestroyAPIView):
    queryset = MenuItem.objects.all()
    serializer_class = MenuItemSerializer

    def get_permissions(self):
        permission_classes = []
        if self.request.method != 'GET':
            permission_classes = [IsAuthenticated, IsManager]
            
        return [permission() for permission in permission_classes]

# --- MANAGEMENT MANAGEMENT ---
@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated, IsManager])
def managers_view(request):
    if request.method == 'GET':
        users = User.objects.filter(groups__name='Manager')
        serializer = UserSerializer(users, many=True)
        return Response(serializer.data)
    
    elif request.method == 'POST':
        username = request.data.get('username')
        if username:
            user = get_object_or_404(User, username=username)
            managers = Group.objects.get(name='Manager')
            managers.user_set.add(user)
            return Response({"message": "User added to the manager group"}, status=status.HTTP_201_CREATED)
        return Response({"message": "error"}, status=status.HTTP_400_BAD_REQUEST)

@api_view(['DELETE'])
@permission_classes([IsAuthenticated, IsManager])
def manager_single_view(request, pk):
    user = get_object_or_404(User, pk=pk)
    managers = Group.objects.get(name='Manager')
    managers.user_set.remove(user)
    return Response({"message": "User removed from the manager group"}, status=status.HTTP_200_OK)


# --- DELIVERY MANAGEMENT ---
@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated, IsManager])
def delivery_crew_view(request):
    if request.method == 'GET':
        users = User.objects.filter(groups__name='Delivery Crew')
        serializer = UserSerializer(users, many=True)
        return Response(serializer.data)
    
    elif request.method == 'POST':
        username = request.data.get('username')
        if username:
            user = get_object_or_404(User, username=username)
            delivery_crew = Group.objects.get(name='Delivery Crew')
            delivery_crew.user_set.add(user)
            return Response({"message": "User added to the delivery crew group"}, status=status.HTTP_201_CREATED)
        return Response({"message": "error"}, status=status.HTTP_400_BAD_REQUEST)

@api_view(['DELETE'])
@permission_classes([IsAuthenticated, IsManager])
def delivery_crew_single_view(request, pk):
    user = get_object_or_404(User, pk=pk)
    delivery_crew = Group.objects.get(name='Delivery Crew')
    delivery_crew.user_set.remove(user)
    return Response({"message": "User removed from the delivery crew group"}, status=status.HTTP_200_OK)

# --- SHOPPING CART MANAGEMENT ---  
class CartView(generics.ListCreateAPIView):
    serializer_class = CartSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Cart.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        menuitem = serializer.validated_data['menuitem']
        quantity = serializer.validated_data['quantity']
        unit_price = menuitem.price
        price = quantity * unit_price
        
        serializer.save(user=self.request.user, unit_price=unit_price, price=price)

    def delete(self, request, *args, **kwargs):
        Cart.objects.filter(user=request.user).delete()
        return Response({"message": "Carrinho esvaziado com sucesso!"}, status=status.HTTP_200_OK)
    

# --- ORDER MANAGEMENT ---
class OrderView(generics.ListCreateAPIView):
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]

    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['status', 'date']
    search_fields = ['user__username']
    ordering_fields = ['total', 'date']

    def get_queryset(self):
        user = self.request.user
        if user.groups.filter(name='Manager').exists():
            return Order.objects.all()
        elif user.groups.filter(name='Delivery Crew').exists():
            return Order.objects.filter(delivery_crew=user)
        else:
            return Order.objects.filter(user=user)

    def create(self, request, *args, **kwargs):
        cart_items = Cart.objects.filter(user=request.user)
        if not cart_items.exists():
            return Response({"message": "Seu carrinho está vazio!"}, status=status.HTTP_400_BAD_REQUEST)
        
        total = sum([item.price for item in cart_items])
        
        order = Order.objects.create(
            user=request.user,
            status=False,
            total=total,
            date=now().date()
        )
        
        for item in cart_items:
            OrderItem.objects.create(
                order=order,
                menuitem=item.menuitem,
                quantity=item.quantity,
                unit_price=item.unit_price,
                price=item.price
            )
            
        cart_items.delete()
        
        return Response({"message": "Pedido criado com sucesso!", "order_id": order.id}, status=status.HTTP_201_CREATED)


class SingleOrderView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.groups.filter(name='Manager').exists():
            return Order.objects.all()
        elif user.groups.filter(name='Delivery Crew').exists():
            return Order.objects.filter(delivery_crew=user)
        else:
            return Order.objects.filter(user=user)

    def update(self, request, *args, **kwargs):
        user = request.user
        order = self.get_object()

        if user.groups.filter(name='Manager').exists():
            delivery_crew_id = request.data.get('delivery_crew')
            order_status = request.data.get('status')
            
            if delivery_crew_id:
                crew = get_object_or_404(User, pk=delivery_crew_id)
                order.delivery_crew = crew
            if order_status is not None:
                order.status = order_status
                
            order.save()
            return Response({"message": "Pedido atualizado pelo Gerente com sucesso!"})

        elif user.groups.filter(name='Delivery Crew').exists():
            order_status = request.data.get('status')
            if order_status is not None:
                order.status = order_status
                order.save()
                return Response({"message": "Status atualizado pelo Entregador com sucesso!"})
            return Response({"message": "Entregadores só podem atualizar o status"}, status=status.HTTP_400_BAD_REQUEST)
            
        else:
            return Response({"message": "Clientes não podem modificar pedidos em andamento"}, status=status.HTTP_403_FORBIDDEN)

    def destroy(self, request, *args, **kwargs):
        if not request.user.groups.filter(name='Manager').exists():
            return Response({"message": "Apenas Gerentes podem deletar pedidos do sistema"}, status=status.HTTP_403_FORBIDDEN)
        return super().destroy(request, *args, **kwargs)