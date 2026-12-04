from rest_framework.generics import ListAPIView
from rest_framework import generics
from rest_framework.permissions import IsAdminUser, AllowAny
from .serializers import CategorySerializer, ProductSerializer, ProductVariantSerializer
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from .models import Category, Product, ProductVariant



class CategoryListView(ListAPIView):
  queryset = Category.objects.all().order_by('id')
  serializer_class = CategorySerializer
  permission_classes = [AllowAny]


class CategoryDetailView(generics.RetrieveAPIView):
  queryset = Category.objects.all()
  serializer_class = CategorySerializer
  permission_classes = [AllowAny]


class CategoryCreateView(generics.CreateAPIView):
  queryset = Category.objects.all()
  serializer_class = CategorySerializer
  permission_classes = [IsAdminUser]



class CategoryUpdateView(generics.UpdateAPIView):
  queryset = Category.objects.all()
  serializer_class = CategorySerializer
  permission_classes = [IsAdminUser]


class CategoryDeleteView(generics.DestroyAPIView):
  queryset = Category.objects.all()
  serializer_class = CategorySerializer
  permission_classes = [IsAdminUser]


class ProductListView(ListAPIView):
  queryset = Product.objects.filter(is_active=True)
  serializer_class = ProductSerializer
  permission_classes = [AllowAny]
  filterset_fields = ['category']
  search_fields = ['name', 'description']
  ordering_fields = ['price', 'created_at']
  ordering = ['id']


class ProductDetailView(generics.RetrieveAPIView):
  queryset = Product.objects.all()
  serializer_class = ProductSerializer
  permission_classes = [AllowAny]


class ProductCreateView(generics.CreateAPIView):
  queryset = Product.objects.all()
  serializer_class = ProductSerializer
  permission_classes = [IsAdminUser]


class ProductUpdateView(generics.UpdateAPIView):
  queryset = Product.objects.all()
  serializer_class = ProductSerializer
  permission_classes = [IsAdminUser]
  parser_classes = [MultiPartParser, FormParser, JSONParser]


class ProductDeleteView(generics.DestroyAPIView):
  queryset = Product.objects.all()
  serializer_class = ProductSerializer
  permission_classes = [IsAdminUser]


class ProductVariantListView(ListAPIView):
  queryset = ProductVariant.objects.all().order_by('id')
  serializer_class = ProductVariantSerializer
  permission_classes = [AllowAny]
  filterset_fields = ['product', 'size', 'color']
  ordering_fields = ['stock', 'created_at']


class ProductVariantDetailView(generics.RetrieveAPIView):
  queryset = ProductVariant.objects.all()
  serializer_class = ProductVariantSerializer
  permission_classes = [AllowAny]


class ProductVariantCreateView(generics.CreateAPIView):
  queryset = ProductVariant.objects.all()
  serializer_class = ProductVariantSerializer
  permission_classes = [IsAdminUser]


class ProductVariantUpdateView(generics.UpdateAPIView):
  queryset = ProductVariant.objects.all()
  serializer_class = ProductVariantSerializer
  permission_classes = [IsAdminUser]


class ProductVariantDeleteView(generics.DestroyAPIView):
  queryset = ProductVariant.objects.all()
  serializer_class = ProductVariantSerializer
  permission_classes = [IsAdminUser]