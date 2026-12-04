
from io import BytesIO

from django.test import TestCase
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile

from PIL import Image
from rest_framework.test import APIClient

from .models import Category, Product, ProductVariant


User = get_user_model()


class ShopFlowAPITest(TestCase):

  def setUp(self):
    self.client = APIClient()

    self.admin = User.objects.create_superuser(
      email='admin@test.com',
      password='testpass123'
    )

    self.category = Category.objects.create(
      name='T-Shirts',
      slug='t-shirts',
      description='T-Shirt category'
    )

    self.product = Product.objects.create(
      name='Black T-Shirt',
      category=self.category,
      slug='black-t-shirt',
      description='Black cotton t-shirt',
      price=25.99
    )

    self.variant_m = ProductVariant.objects.create(
      product=self.product,
      size='M',
      color='Black',
      stock=7
    )

    self.variant_l = ProductVariant.objects.create(
      product=self.product,
      size='L',
      color='Black',
      stock=15
    )

  def create_test_image(self):
    image_buffer = BytesIO()

    test_image = Image.new(
      'RGB',
      (100, 100),
      color='red'
    )

    test_image.save(image_buffer, format='JPEG')
    image_buffer.seek(0)

    return SimpleUploadedFile(
      name='test.jpg',
      content=image_buffer.getvalue(),
      content_type='image/jpeg'
    )

  # -------------------------
  # CATEGORY TESTS
  # -------------------------

  def test_category_list(self):
    response = self.client.get('/api/categories/')

    self.assertEqual(response.status_code, 200)
    self.assertEqual(response.data['count'], 1)

  def test_category_detail(self):
    response = self.client.get(
      f'/api/categories/{self.category.id}/'
    )

    self.assertEqual(response.status_code, 200)
    self.assertEqual(response.data['name'], 'T-Shirts')

  def test_category_detail_not_found(self):
    response = self.client.get('/api/categories/99999/')

    self.assertEqual(response.status_code, 404)

  def test_admin_can_create_category(self):
    self.client.force_authenticate(user=self.admin)

    response = self.client.post(
      '/api/categories/create/',
      {
        'name': 'Jeans',
        'slug': 'jeans',
        'description': 'Jeans category'
      },
      format='json'
    )

    self.assertEqual(response.status_code, 201)
    self.assertTrue(
      Category.objects.filter(slug='jeans').exists()
    )

  def test_unauthenticated_user_cannot_create_category(self):
    response = self.client.post(
      '/api/categories/create/',
      {
        'name': 'Jeans',
        'slug': 'jeans'
      },
      format='json'
    )

    self.assertEqual(response.status_code, 401)

  def test_admin_can_update_category(self):
    self.client.force_authenticate(user=self.admin)

    response = self.client.patch(
      f'/api/categories/{self.category.id}/update/',
      {'name': 'Updated T-Shirts'},
      format='json'
    )

    self.assertEqual(response.status_code, 200)

    self.category.refresh_from_db()

    self.assertEqual(
      self.category.name,
      'Updated T-Shirts'
    )

  def test_admin_can_delete_category(self):
    self.client.force_authenticate(user=self.admin)

    response = self.client.delete(
      f'/api/categories/{self.category.id}/delete/'
    )

    self.assertEqual(response.status_code, 204)
    self.assertFalse(
      Category.objects.filter(id=self.category.id).exists()
    )

  def test_unauthenticated_user_cannot_update_category(self):
    response = self.client.patch(
      f'/api/categories/{self.category.id}/update/',
      {'name': 'Hacked'},
      format='json'
    )

    self.assertEqual(response.status_code, 401)

  def test_unauthenticated_user_cannot_delete_category(self):
    response = self.client.delete(
      f'/api/categories/{self.category.id}/delete/'
    )

    self.assertEqual(response.status_code, 401)

  # -------------------------
  # PRODUCT MODEL TESTS
  # -------------------------

  def test_total_stock(self):
    self.assertEqual(self.product.total_stock, 22)

  def test_total_stock_without_variants(self):
    product = Product.objects.create(
      name='White T-Shirt',
      category=self.category,
      slug='white-t-shirt',
      price=20.00
    )

    self.assertEqual(product.total_stock, 0)

  # -------------------------
  # PRODUCT API TESTS
  # -------------------------

  def test_product_list(self):
    response = self.client.get('/api/products/')

    self.assertEqual(response.status_code, 200)
    self.assertEqual(response.data['count'], 1)

  def test_product_detail(self):
    response = self.client.get(
      f'/api/products/{self.product.id}/'
    )

    self.assertEqual(response.status_code, 200)
    self.assertEqual(response.data['name'], 'Black T-Shirt')
    self.assertEqual(response.data['total_stock'], 22)

  def test_product_detail_not_found(self):
    response = self.client.get('/api/products/99999/')

    self.assertEqual(response.status_code, 404)

  def test_product_list_filter_by_category(self):
    response = self.client.get(
      f'/api/products/?category={self.category.id}'
    )

    self.assertEqual(response.status_code, 200)
    self.assertEqual(response.data['count'], 1)

  def test_product_list_search(self):
    response = self.client.get(
      '/api/products/?search=Black'
    )

    self.assertEqual(response.status_code, 200)
    self.assertEqual(response.data['count'], 1)

  def test_product_list_ordering(self):
    second_product = Product.objects.create(
      name='White T-Shirt',
      category=self.category,
      slug='white-t-shirt',
      price=15.00
    )

    response = self.client.get(
      '/api/products/?ordering=price'
    )

    self.assertEqual(response.status_code, 200)
    self.assertEqual(response.data['results'][0]['id'], second_product.id)

  def test_inactive_product_not_in_list(self):
    Product.objects.create(
      name='Inactive T-Shirt',
      category=self.category,
      slug='inactive-t-shirt',
      price=10.00,
      is_active=False
    )

    response = self.client.get('/api/products/')

    self.assertEqual(response.status_code, 200)
    self.assertEqual(response.data['count'], 1)

  def test_admin_can_create_product(self):
    self.client.force_authenticate(user=self.admin)

    response = self.client.post(
      '/api/products/create/',
      {
        'name': 'Red T-Shirt',
        'category': self.category.id,
        'slug': 'red-t-shirt',
        'description': 'Red cotton t-shirt',
        'price': '30.00',
        'image': self.create_test_image()
      },
      format='multipart'
    )

    self.assertEqual(response.status_code, 201)
    self.assertTrue(
      Product.objects.filter(slug='red-t-shirt').exists()
    )

  def test_unauthenticated_user_cannot_create_product(self):
    response = self.client.post(
      '/api/products/create/',
      {},
      format='json'
    )

    self.assertEqual(response.status_code, 401)

  def test_admin_can_update_product(self):
    self.client.force_authenticate(user=self.admin)

    response = self.client.patch(
      f'/api/products/{self.product.id}/update/',
      {
        'name': 'Updated Black T-Shirt',
        'price': '35.00'
      },
      format='json'
    )

    self.assertEqual(response.status_code, 200)

    self.product.refresh_from_db()

    self.assertEqual(
      self.product.name,
      'Updated Black T-Shirt'
    )

    self.assertEqual(
      self.product.price,
      35.00
    )

  def test_admin_can_delete_product(self):
    self.client.force_authenticate(user=self.admin)

    response = self.client.delete(
      f'/api/products/{self.product.id}/delete/'
    )

    self.assertEqual(response.status_code, 204)
    self.assertFalse(
      Product.objects.filter(id=self.product.id).exists()
    )

  def test_unauthenticated_user_cannot_update_product(self):
    response = self.client.patch(
      f'/api/products/{self.product.id}/update/',
      {'name': 'Hacked Product'},
      format='json'
    )

    self.assertEqual(response.status_code, 401)

  def test_unauthenticated_user_cannot_delete_product(self):
    response = self.client.delete(
      f'/api/products/{self.product.id}/delete/'
    )

    self.assertEqual(response.status_code, 401)

  # -------------------------
  # PRODUCT VARIANT TESTS
  # -------------------------

  def test_variant_list(self):
    response = self.client.get('/api/product-variants/')

    self.assertEqual(response.status_code, 200)
    self.assertEqual(response.data['count'], 2)

  def test_variant_detail(self):
    response = self.client.get(
      f'/api/product-variants/{self.variant_m.id}/'
    )

    self.assertEqual(response.status_code, 200)
    self.assertEqual(response.data['size'], 'M')

  def test_variant_detail_not_found(self):
    response = self.client.get(
      '/api/product-variants/99999/'
    )

    self.assertEqual(response.status_code, 404)

  def test_variant_filter_by_product(self):
    response = self.client.get(
      f'/api/product-variants/?product={self.product.id}'
    )

    self.assertEqual(response.status_code, 200)
    self.assertEqual(response.data['count'], 2)

  def test_variant_filter_by_size(self):
    response = self.client.get(
      '/api/product-variants/?size=M'
    )

    self.assertEqual(response.status_code, 200)
    self.assertEqual(response.data['count'], 1)

  def test_variant_filter_by_color(self):
    response = self.client.get(
      '/api/product-variants/?color=Black'
    )

    self.assertEqual(response.status_code, 200)
    self.assertEqual(response.data['count'], 2)

  def test_variant_ordering_by_stock(self):
    response = self.client.get(
      '/api/product-variants/?ordering=stock'
    )

    self.assertEqual(response.status_code, 200)
    self.assertEqual(
      response.data['results'][0]['stock'],
      7
    )

  def test_admin_can_create_variant(self):
    self.client.force_authenticate(user=self.admin)

    response = self.client.post(
      '/api/product-variants/create/',
      {
        'product': self.product.id,
        'size': 'XL',
        'color': 'Black',
        'stock': 10
      },
      format='json'
    )

    self.assertEqual(response.status_code, 201)
    self.assertTrue(
      ProductVariant.objects.filter(
        product=self.product,
        size='XL',
        color='Black'
      ).exists()
    )

  def test_unauthenticated_user_cannot_create_variant(self):
    response = self.client.post(
      '/api/product-variants/create/',
      {
        'product': self.product.id,
        'size': 'XL',
        'color': 'Black',
        'stock': 10
      },
      format='json'
    )

    self.assertEqual(response.status_code, 401)

  def test_admin_can_update_variant(self):
    self.client.force_authenticate(user=self.admin)

    response = self.client.patch(
      f'/api/product-variants/{self.variant_m.id}/update/',
      {'stock': 20},
      format='json'
    )

    self.assertEqual(response.status_code, 200)

    self.variant_m.refresh_from_db()

    self.assertEqual(self.variant_m.stock, 20)

  def test_admin_can_delete_variant(self):
    self.client.force_authenticate(user=self.admin)

    response = self.client.delete(
      f'/api/product-variants/{self.variant_m.id}/delete/'
    )

    self.assertEqual(response.status_code, 204)
    self.assertFalse(
      ProductVariant.objects.filter(
        id=self.variant_m.id
      ).exists()
    )

  def test_unauthenticated_user_cannot_update_variant(self):
    response = self.client.patch(
      f'/api/product-variants/{self.variant_m.id}/update/',
      {'stock': 100},
      format='json'
    )

    self.assertEqual(response.status_code, 401)

  def test_unauthenticated_user_cannot_delete_variant(self):
    response = self.client.delete(
      f'/api/product-variants/{self.variant_m.id}/delete/'
    )

    self.assertEqual(response.status_code, 401)

  def test_duplicate_variant_is_rejected(self):
    self.client.force_authenticate(user=self.admin)

    response = self.client.post(
      '/api/product-variants/create/',
      {
        'product': self.product.id,
        'size': 'M',
        'color': 'Black',
        'stock': 5
      },
      format='json'
    )

    self.assertEqual(response.status_code, 400)

  def test_total_stock_updates_after_variant_creation(self):
    ProductVariant.objects.create(
      product=self.product,
      size='XL',
      color='Black',
      stock=10
    )

    self.assertEqual(self.product.total_stock, 32)

  def test_total_stock_updates_after_variant_deletion(self):
    self.variant_m.delete()

    self.assertEqual(self.product.total_stock, 15)
