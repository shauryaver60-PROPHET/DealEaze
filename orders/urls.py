
from django.urls import path
from . import views

urlpatterns = [
    path('checkout/', views.checkout, name='checkout'),
    path('success/', views.order_success, name='order_success'),
    path('my-orders/', views.my_orders, name='my_orders'),
    path('details/<str:order_id>/', views.order_detail, name='order_detail'),
    path('cancel/<str:order_id>/', views.cancel_order, name='cancel_order'),

    # Admin Order Management
    path('admin-orders/', views.admin_order_list, name='admin_order_list'),
    path('admin-orders/update/<str:order_id>/', views.update_order_status, name='update_order_status'),
]
