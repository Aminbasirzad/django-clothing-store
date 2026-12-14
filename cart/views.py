
from django.db import transaction
from django.shortcuts import get_object_or_404

from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from rest_framework.response import Response

from products.models import ProductVariant

from .serializers import (
  CartSerializer,
  AddToCartSerializer,
  UpdateCartItemSerializer
)
from .models import CartItem, Cart


class CartDetailView(generics.RetrieveAPIView):
  serializer_class = CartSerializer
  permission_classes = [IsAuthenticated]

  def get_object(self):
    cart, created = Cart.objects.get_or_create(
      user=self.request.user
    )
    return cart


class AddToCartView(APIView):
  serializer_class = AddToCartSerializer
  permission_classes = [IsAuthenticated]

  @transaction.atomic
  def post(self, request):
    serializer = AddToCartSerializer(data=request.data)

    if not serializer.is_valid():
      return Response(
        serializer.errors,
        status=status.HTTP_400_BAD_REQUEST
      )

    quantity = serializer.validated_data['quantity']
    product_variant_id = serializer.validated_data['product_variant'].pk

    cart, created = Cart.objects.get_or_create(
      user=request.user
    )

    cart = Cart.objects.select_for_update().get(
      pk=cart.pk
    )

    product_variant = get_object_or_404(
      ProductVariant.objects.select_for_update(),
      pk=product_variant_id
    )

    item = CartItem.objects.select_for_update().filter(
      cart=cart,
      product_variant=product_variant
    ).first()

    if item is not None:
      new_quantity = item.quantity + quantity
    else:
      new_quantity = quantity

    if new_quantity > product_variant.stock:
      return Response(
        {"error": "Insufficient stock"},
        status=status.HTTP_400_BAD_REQUEST
      )

    if item is not None:
      item.quantity = new_quantity
      item.save(
        update_fields=['quantity', 'updated_at']
      )
    else:
      CartItem.objects.create(
        cart=cart,
        product_variant=product_variant,
        quantity=quantity
      )

    return Response(
      {"message": "Item added to cart successfully"},
      status=status.HTTP_200_OK
    )


class UpdateCartItemView(APIView):
  serializer_class = UpdateCartItemSerializer
  permission_classes = [IsAuthenticated]

  @transaction.atomic
  def put(self, request, pk):
    cart = get_object_or_404(
      Cart.objects.select_for_update(),
      user=request.user
    )

    cart_item = get_object_or_404(
      CartItem.objects.select_for_update(),
      cart=cart,
      id=pk
    )

    serializer = UpdateCartItemSerializer(data=request.data)

    if not serializer.is_valid():
      return Response(
        serializer.errors,
        status=status.HTTP_400_BAD_REQUEST
      )

    quantity = serializer.validated_data['quantity']

    product_variant = get_object_or_404(
      ProductVariant.objects.select_for_update(),
      pk=cart_item.product_variant_id
    )

    if quantity > product_variant.stock:
      return Response(
        {"error": "Insufficient stock"},
        status=status.HTTP_400_BAD_REQUEST
      )

    cart_item.quantity = quantity

    cart_item.save(
      update_fields=['quantity', 'updated_at']
    )

    return Response(
      {"message": "Cart item updated successfully"},
      status=status.HTTP_200_OK
    )


class DeleteCartItemView(APIView):
  serializer_class = CartSerializer
  permission_classes = [IsAuthenticated]

  @transaction.atomic
  def delete(self, request, pk):
    cart = get_object_or_404(
      Cart.objects.select_for_update(),
      user=request.user
    )

    delete_item = get_object_or_404(
      CartItem.objects.select_for_update(),
      cart=cart,
      id=pk
    )

    delete_item.delete()

    return Response(
      {"message": "Cart item deleted successfully"},
      status=status.HTTP_200_OK
    )


class ClearCartView(APIView):
  serializer_class = CartSerializer
  permission_classes = [IsAuthenticated]

  @transaction.atomic
  def delete(self, request):
    cart = get_object_or_404(
      Cart.objects.select_for_update(),
      user=request.user
    )

    cart.items.all().delete()

    return Response(
      {"message": "Cart cleared successfully"},
      status=status.HTTP_200_OK
    )
