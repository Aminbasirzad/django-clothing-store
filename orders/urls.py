from django.urls import path
from .views import CreateOrderView, OrderListView, OrderDetailView, CancelOrderView, UpdateOrderStatusView

urlpatterns = [
  path('create/', CreateOrderView.as_view(), name='order-create'),
  path('', OrderListView.as_view(), name='order-list'),
  path('<int:pk>/', OrderDetailView.as_view(), name='order-detail'),
  path('<int:pk>/cancel/', CancelOrderView.as_view(), name='order-cancel'),
  path('<int:pk>/status/', UpdateOrderStatusView.as_view(), name='order-status-update'),
]