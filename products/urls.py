
from django.urls import path
from . import views

urlpatterns = [
    # Product Listing
    path('', views.product_list, name='product_list'),

    # Admin Product Management
    path('admin-products/', views.admin_product_list, name='admin_product_list'),

    path('admin-products/add/', views.add_product, name='add_product'),

    path('admin-products/edit/<str:product_id>/', views.edit_product, name='edit_product'),

    path('admin-products/delete/<str:product_id>/', views.delete_product, name='delete_product'),

    # Product Reviews
    path('<str:product_id>/review/', views.submit_review, name='submit_review'),

    # Product Details (keep this route last)
    path('<str:product_id>/', views.product_detail, name='product_detail'),
]
