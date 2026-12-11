from django.urls import path
from .views import CartDetailView, AddToCartView, UpdateCartItemView, DeleteCartItemView, ClearCartView

urlpatterns = [
  path('cart/', CartDetailView.as_view(), name='cart-detail'),
  path('cart/add/', AddToCartView.as_view(), name='cart-add'),
  path('cart/items/<int:pk>/update/', UpdateCartItemView.as_view(), name='cart-item-update'),
  path('cart/items/<int:pk>/delete/', DeleteCartItemView.as_view(), name='cart-item-delete'),
  path('cart/clear/', ClearCartView.as_view(), name='cart-clear'),
]