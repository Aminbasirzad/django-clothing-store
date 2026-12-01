from django.urls import path
from .views import CategoryListView, ProductListView, ProductCreateView, CategoryCreateView, ProductDeleteView, ProductUpdateView, ProductDetailView, CategoryDeleteView, CategoryDetailView, CategoryUpdateView, ProductVariantListView, ProductVariantDetailView, ProductVariantCreateView, ProductVariantUpdateView, ProductVariantDeleteView


urlpatterns = [
    path('categories/', CategoryListView.as_view(), name='category-list'),
    path('categories/create/', CategoryCreateView.as_view(), name='category-create'),
    path('categories/<int:pk>/', CategoryDetailView.as_view(), name='category-detail'),
    path('categories/<int:pk>/update/', CategoryUpdateView.as_view(), name='category-update'),
    path('categories/<int:pk>/delete/', CategoryDeleteView.as_view(), name='category-delete'),

    path('products/', ProductListView.as_view(), name='product-list'),
    path('products/create/', ProductCreateView.as_view(), name='product-create'),
    path('products/<int:pk>/', ProductDetailView.as_view(), name='product-detail'),
    path('products/<int:pk>/update/', ProductUpdateView.as_view(), name='product-update'),
    path('products/<int:pk>/delete/', ProductDeleteView.as_view(), name='product-delete'),

    path('product-variants/', ProductVariantListView.as_view(), name='product-variant-list'),
    path('product-variants/<int:pk>/', ProductVariantDetailView.as_view(), name='product-variant-detail'),
    path('product-variants/create/', ProductVariantCreateView.as_view(), name='product-variant-create'),
    path('product-variants/<int:pk>/update/', ProductVariantUpdateView.as_view(), name='product-variant-update'),
    path('product-variants/<int:pk>/delete/', ProductVariantDeleteView.as_view(), name='product-variant-delete'),
]
