
from decimal import Decimal

from django.db import transaction
from django.shortcuts import get_object_or_404

from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from rest_framework.response import Response
from rest_framework import status
from rest_framework.generics import ListAPIView, RetrieveAPIView

from cart.models import Cart
from products.models import ProductVariant

from .models import Order, OrderItem
from .serializers import OrderSerializer


class CreateOrderView(APIView):
  permission_classes = [IsAuthenticated]

  @transaction.atomic
  def post(self, request):
    cart = Cart.objects.select_for_update().filter(
      user=request.user
    ).first()

    if cart is None:
      return Response(
        {"error": "Cart is empty"},
        status=status.HTTP_400_BAD_REQUEST
      )

    cart_items = list(
      cart.items.select_related(
        'product_variant__product'
      ).order_by(
        'product_variant_id'
      ).select_for_update(
        of=('product_variant',)
      )
    )

    if not cart_items:
      return Response(
        {"error": "Cart is empty"},
        status=status.HTTP_400_BAD_REQUEST
      )

    total_price = Decimal('0')

    for item in cart_items:
      if item.quantity > item.product_variant.stock:
        return Response(
          {"error": "Insufficient stock"},
          status=status.HTTP_400_BAD_REQUEST
        )

      total_price += (
        item.product_variant.product.price * item.quantity
      )

    order = Order.objects.create(
      user=request.user,
      total_price=total_price,
      status=Order.Status.PENDING
    )

    for item in cart_items:
      OrderItem.objects.create(
        order=order,
        product_variant=item.product_variant,
        quantity=item.quantity,
        price=item.product_variant.product.price
      )

      item.product_variant.stock -= item.quantity

      item.product_variant.save(
        update_fields=['stock', 'updated_at']
      )

    cart.items.all().delete()

    return Response(
      OrderSerializer(order).data,
      status=status.HTTP_201_CREATED
    )


class OrderListView(ListAPIView):
  serializer_class = OrderSerializer
  permission_classes = [IsAuthenticated]

  def get_queryset(self):
    return Order.objects.filter(
      user=self.request.user
    ).order_by('-created_at')


class OrderDetailView(RetrieveAPIView):
  serializer_class = OrderSerializer
  permission_classes = [IsAuthenticated]

  def get_queryset(self):
    return Order.objects.filter(
      user=self.request.user
    )


class CancelOrderView(APIView):
  permission_classes = [IsAuthenticated]

  @transaction.atomic
  def post(self, request, pk):
    order = get_object_or_404(
      Order.objects.select_for_update(),
      pk=pk,
      user=request.user
    )

    if order.status != Order.Status.PENDING:
      return Response(
        {"error": "Only pending orders can be cancelled"},
        status=status.HTTP_400_BAD_REQUEST
      )

    order_items = order.items.order_by(
      'product_variant_id'
    )

    variants = ProductVariant.objects.select_for_update().filter(
      id__in=order_items.values_list(
        'product_variant_id',
        flat=True
      )
    ).order_by('id')

    variants_by_id = {
      variant.id: variant
      for variant in variants
    }

    for item in order_items:
      variant = variants_by_id[item.product_variant_id]

      variant.stock += item.quantity

      variant.save(
        update_fields=['stock', 'updated_at']
      )

    order.status = Order.Status.CANCELLED

    order.save(
      update_fields=['status', 'updated_at']
    )

    return Response(
      {
        "message": "Order cancelled successfully",
        "status": order.status
      },
      status=status.HTTP_200_OK
    )


class UpdateOrderStatusView(APIView):
  permission_classes = [IsAdminUser]

  @transaction.atomic
  def patch(self, request, pk):
    order = get_object_or_404(
      Order.objects.select_for_update(),
      pk=pk
    )

    new_status = request.data.get('status')

    if new_status not in Order.Status.values:
      return Response(
        {"error": "Invalid order status"},
        status=status.HTTP_400_BAD_REQUEST
      )

    if order.status == Order.Status.PENDING:
      allowed_statuses = [Order.Status.PAID]

    elif order.status == Order.Status.PAID:
      allowed_statuses = [Order.Status.SHIPPED]

    elif order.status == Order.Status.SHIPPED:
      allowed_statuses = [Order.Status.DELIVERED]

    else:
      allowed_statuses = []

    if new_status not in allowed_statuses:
      return Response(
        {"error": "Invalid status transition"},
        status=status.HTTP_400_BAD_REQUEST
      )

    order.status = new_status

    order.save(
      update_fields=['status', 'updated_at']
    )

    return Response(
      {
        "message": "Order status updated successfully",
        "status": order.status
      },
      status=status.HTTP_200_OK
    )
