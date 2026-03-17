from django.urls import path
from . import views

urlpatterns = [
    path('categories', views.CategoryView.as_view()),
    path('menu-items', views.MenuItemsView.as_view()),
    path('menu-items/<int:pk>', views.SingleMenuItemView.as_view()),

    # GROUP ROUTES:
    path('groups/manager/users', views.managers_view),
    path('groups/manager/users/<int:pk>', views.manager_single_view),
    path('groups/delivery-crew/users', views.delivery_crew_view),
    path('groups/delivery-crew/users/<int:pk>', views.delivery_crew_single_view),

    
    # SHOPPING CART ROUTE:
    path('cart/menu-items', views.CartView.as_view()),

    # ORDER MANAGEMENT
    path('orders', views.OrderView.as_view()),
    path('orders/<int:pk>', views.SingleOrderView.as_view()),
]