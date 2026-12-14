
from decimal import Decimal

from django.db import transaction
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from rest_framework.generics import ListAPIView, RetrieveAPIView
from django.shortcuts import get_object_or_404
from django.db import transaction

from cart.models import Cart
from .models import Order, OrderItem
from .serializers import OrderSerializer


class CreateOrderView(APIView):
  permission_classes = [IsAuthenticated]

  @transaction.atomic
  def post(self, request):
    cart = Cart.objects.filter(
      user=request.user
    ).first()

    if cart is None or not cart.items.exists():
      return Response(
        {"error": "Cart is empty"},
        status=status.HTTP_400_BAD_REQUEST
      )

    cart_items = list(
      cart.items.select_related(
        'product_variant__product'
      )
    )

    total_price = Decimal('0')

    # Calculate total price
    for item in cart_items:
      total_price += (
        item.product_variant.product.price * item.quantity
      )

    # Check stock
    for item in cart_items:
      if item.quantity > item.product_variant.stock:
        return Response(
          {"error": "Insufficient stock"},
          status=status.HTTP_400_BAD_REQUEST
        )

    # Create order
    order = Order.objects.create(
      user=request.user,
      total_price=total_price,
      status=Order.Status.PENDING
    )

    # Create order items and decrease stock
    for item in cart_items:
      OrderItem.objects.create(
        order=order,
        product_variant=item.product_variant,
        quantity=item.quantity,
        price=item.product_variant.product.price
      )

      item.product_variant.stock -= item.quantity
      item.product_variant.save(
        update_fields=['stock']
      )

    # Clear cart
    cart.items.all().delete()

    return Response(
      OrderSerializer(order).data,
      status=status.HTTP_201_CREATED
    )


class OrderListView(ListAPIView):
  serializer_class = OrderSerializer
  permission_classes = [IsAuthenticated]

  def get_queryset(self):
    return Order.objects.filter(user=self.request.user)


class OrderDetailView(RetrieveAPIView):
  serializer_class = OrderSerializer
  permission_classes = [IsAuthenticated]

  def get_queryset(self):
    return Order.objects.filter(user=self.request.user)


class CancelOrderView(APIView):
  permission_classes = [IsAuthenticated]
  
  @transaction.atomic
  def post(self, request, pk):
    order = get_object_or_404(
      Order,
      pk=pk,
      user=request.user
    )

    if order.status != Order.Status.PENDING:
      return Response(
        {"error": "Only pending orders can be cancelled"},
        status=status.HTTP_400_BAD_REQUEST
      )

    for item in order.items.all():
      variant = item.product_variant
      variant.stock += item.quantity
      variant.save(update_fields=['stock', 'updated_at'])

    order.status = Order.Status.CANCELLED
    order.save(update_fields=['status', 'updated_at'])

    return Response(
      {
       "message": "Order cancelled successfully",
       "status": order.status
     },
      status=status.HTTP_200_OK
     )