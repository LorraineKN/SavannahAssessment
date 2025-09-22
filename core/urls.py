from django.urls import path
from . import views
from .health import health_check

urlpatterns = [
    # Health check
    path('health/', health_check, name='health-check'),
    
    # Customer endpoints
    path('customers/', views.CustomerListCreateView.as_view(), name='customer-list-create'),
    path('customers/<uuid:pk>/', views.CustomerDetailView.as_view(), name='customer-detail'),
    path('customers/<uuid:customer_id>/orders/', views.CustomerOrdersView.as_view(), name='customer-orders'),
    
    # Order endpoints
    path('orders/', views.OrderListCreateView.as_view(), name='order-list-create'),
    path('orders/<uuid:pk>/', views.OrderDetailView.as_view(), name='order-detail'),
]