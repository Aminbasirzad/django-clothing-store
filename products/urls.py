from django.urls import path
from .views import CategoryListView, ProductListView, ProductCreateView, CategoryCreateView, ProductDeleteView, ProductUpdateView, ProductDetailView, CategoryDeleteView, CategoryDetailView, CategoryUpdateView

urlpatterns = [
  path('categories/', CategoryListView.as_view(), name='categories'),
  path('products/', ProductListView.as_view(), name='products'),
  path('categories/create/', CategoryCreateView.as_view(), name='categories_create'),
  path('products/create/', ProductCreateView.as_view(), name='products_create'),
  path('products/<int:pk>/', ProductDetailView.as_view()),
  path('products/<int:pk>/update/', ProductUpdateView.as_view()),
  path('products/<int:pk>/delete/', ProductDeleteView.as_view()),
  path('categories/<int:pk>/', CategoryDetailView.as_view()),
  path('categories/<int:pk>/update/', CategoryUpdateView.as_view()),
  path('categories/<int:pk>/delete/', CategoryDeleteView.as_view()),
]