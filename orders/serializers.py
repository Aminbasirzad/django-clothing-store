from rest_framework import serializers
from .models import Order, OrderItem


class OrderItemSerializer(serializers.ModelSerializer):
  class Meta:
    model = OrderItem
    fields = [
      'id',
      'product_variant',
      'quantity',
      'price',
    ]


class OrderSerializer(serializers.ModelSerializer):
  items = OrderItemSerializer(
    many=True,
    read_only=True
  )

  class Meta:
    model = Order
    fields = [
      'id',
      'user',
      'status',
      'total_price',
      'items',
      'created_at',
      'updated_at',
    ]


class UpdateOrderStatusSerializer(serializers.Serializer):
  status = serializers.ChoiceField(
    choices=Order.Status.choices
  )


class OrderActionResponseSerializer(serializers.Serializer):
  message = serializers.CharField()
  status = serializers.CharField(required=False)