
from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from rest_framework.response import Response
from django.shortcuts import get_object_or_404

from .serializers import CartSerializer, AddToCartSerializer, UpdateCartItemSerializer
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
  permission_classes = [IsAuthenticated]

  def post(self, request):
    serializer = AddToCartSerializer(data=request.data)

    if not serializer.is_valid():
      return Response(
        serializer.errors,
        status=status.HTTP_400_BAD_REQUEST
      )

    product_variant = serializer.validated_data['product_variant']
    quantity = serializer.validated_data['quantity']

    cart, created = Cart.objects.get_or_create(
      user=self.request.user
    )

    item, created = CartItem.objects.get_or_create(
      cart=cart,
      product_variant=product_variant
    )

    if not created:
      if item.quantity + quantity > product_variant.stock:
        return Response(
          {"error": "Insufficient stock"},
          status=status.HTTP_400_BAD_REQUEST
        )

      item.quantity += quantity

    else:
      if quantity > product_variant.stock:
        return Response(
          {"error": "Insufficient stock"},
          status=status.HTTP_400_BAD_REQUEST
        )

      item.quantity = quantity

    item.save()

    return Response(
      {"message": "Item added to cart successfully"},
      status=status.HTTP_200_OK
    )


class UpdateCartItemView(APIView):
  permission_classes = [IsAuthenticated]

  def put(self, request, pk):
    cart_item = get_object_or_404(
      CartItem,
      cart__user=request.user,
      id=pk
      )

    serializer = UpdateCartItemSerializer(data=request.data)

    if not serializer.is_valid():
      return Response(
        serializer.errors,
        status=status.HTTP_400_BAD_REQUEST
      )

    quantity = serializer.validated_data['quantity']

    if quantity > cart_item.product_variant.stock:
      return Response(
        {"error": "Insufficient stock"},
        status=status.HTTP_400_BAD_REQUEST
      )
    cart_item.quantity = quantity

    cart_item.save()

    return Response(
      {"message": "Cart item updated successfully"},
      status=status.HTTP_200_OK
    )


class DeleteCartItemView(APIView):
  permission_classes = [IsAuthenticated]

  def delete(self, request, pk):
    delete_item = get_object_or_404(
      CartItem,
      cart__user=request.user,
      id=pk

    )
    delete_item.delete()
    return Response(
      {"message": "Cart item deleted successfully"},
      status=status.HTTP_200_OK
    )