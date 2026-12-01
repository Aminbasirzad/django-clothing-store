from rest_framework import serializers
from .models import Category, Product, ProductVariant

class CategorySerializer(serializers.ModelSerializer):
  class Meta:
    model = Category
    fields = [
      'id',
      'name',
      'description',
      'slug',
    ]


class ProductSerializer(serializers.ModelSerializer):
  class Meta:
    model = Product
    fields = [
      'id',
      'name',
      'slug',
      'category',
      'description',
      'price',
      'image',
    ]

class ProductVariantSerializer(serializers.ModelSerializer):
  class Meta:
    model = ProductVariant
    fields = [
      'id',
      'product',
      'size',
      'color',
      'stock',
      'created_at',
      'updated_at',
    ]
    read_only_fields = ['id', 'created_at', 'updated_at']