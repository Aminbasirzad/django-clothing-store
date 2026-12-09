from rest_framework import serializers
from .models import Cart, CartItem
from products.models import ProductVariant

class CartItemSerializer(serializers.ModelSerializer):
  class Meta:
    model = CartItem
    fields = [
      'id',
      'product_variant',
      'quantity',
      'created_at'
    ]


class CartSerializer(serializers.ModelSerializer):
  items = CartItemSerializer(
    many=True,
    read_only=True
  )
  
  class Meta:
    model = Cart
    fields = [
      'id',
      'items',
      'updated_at',
      'created_at',
    ]


class AddToCartSerializer(serializers.Serializer):
  product_variant = serializers.PrimaryKeyRelatedField(
  queryset=ProductVariant.objects.all()
)

  quantity = serializers.IntegerField(min_value=1)


class UpdateCartItemSerializer(serializers.Serializer):
  quantity = serializers.IntegerField(min_value=1)