from rest_framework.generics import ListAPIView
from rest_framework import generics
from rest_framework.permissions import IsAdminUser, AllowAny
from .serializers import CategorySerializer, ProductSerializer
from .models import Category, Product
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser


class CategoryListView(ListAPIView):
  queryset = Category.objects.all()
  serializer_class = CategorySerializer
  permission_classes = [AllowAny]


class CategoryDetailView(generics.RetrieveAPIView):
  queryset = Category.objects.all()
  serializer_class = CategorySerializer
  permission_classes = [AllowAny]


class CategoryUpdateView(generics.UpdateAPIView):
  queryset = Category.objects.all()
  serializer_class = CategorySerializer
  permission_classes = [IsAdminUser]


class CategoryDeleteView(generics.DestroyAPIView):
  queryset = Category.objects.all()
  serializer_class = CategorySerializer
  permission_classes = [IsAdminUser]


class ProductListView(ListAPIView):
  queryset = Product.objects.all()
  serializer_class = ProductSerializer
  permission_classes = [AllowAny]
  filterset_fields = ['category', 'is_active']
  search_fields = ['name', 'description']
  ordering_fields = ['price', 'created_at']


class CategoryCreateView(generics.CreateAPIView):
  queryset = Category.objects.all()
  serializer_class = CategorySerializer
  permission_classes = [IsAdminUser]


class ProductCreateView(generics.CreateAPIView):
  queryset = Product.objects.all()
  serializer_class = ProductSerializer
  permission_classes = [IsAdminUser]


class ProductDetailView(generics.RetrieveAPIView):
  queryset = Product.objects.all()
  serializer_class = ProductSerializer
  permission_classes = [AllowAny]


class ProductUpdateView(generics.UpdateAPIView):
  queryset = Product.objects.all()
  serializer_class = ProductSerializer
  permission_classes = [IsAdminUser]
  parser_classes = [MultiPartParser, FormParser, JSONParser]


class ProductDeleteView(generics.DestroyAPIView):
  queryset = Product.objects.all()
  serializer_class = ProductSerializer
  permission_classes = [IsAdminUser]