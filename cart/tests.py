
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.db import close_old_connections
from django.test import TransactionTestCase, skipUnlessDBFeature
from django.urls import reverse

from rest_framework import status
from rest_framework.test import APIClient
from rest_framework.test import APITestCase, APIClient

from products.models import Category, Product, ProductVariant
from .models import Cart, CartItem

from decimal import Decimal


User = get_user_model()


class CartAPITestCase(APITestCase):

  def setUp(self):
    self.user = User.objects.create_user(
      email='user@test.com',
      password='Test123456'
    )

    self.client.force_authenticate(user=self.user)

    self.category = Category.objects.create(
      name='T-shirts',
      slug='t-shirts'
    )

    self.product = Product.objects.create(
      name='Black T-shirt',
      category=self.category,
      slug='black-t-shirt',
      price=250000,
      image=SimpleUploadedFile(
        'test.jpg',
        b'test image content',
        content_type='image/jpeg'
      )
    )

    self.variant = ProductVariant.objects.create(
      product=self.product,
      size='M',
      color='Black',
      stock=10
    )

    self.cart = Cart.objects.create(
      user=self.user
    )

  def test_get_cart(self):
    url = reverse('cart-detail')

    response = self.client.get(url)

    self.assertEqual(
      response.status_code,
      status.HTTP_200_OK
    )

  def test_add_to_cart(self):
    url = reverse('cart-add')

    data = {
      'product_variant': self.variant.id,
      'quantity': 2
    }

    response = self.client.post(url, data)

    self.assertEqual(
      response.status_code,
      status.HTTP_200_OK
    )

    self.assertTrue(
      CartItem.objects.filter(
        cart=self.cart,
        product_variant=self.variant,
        quantity=2
      ).exists()
    )

  def test_update_cart_item(self):
    item = CartItem.objects.create(
      cart=self.cart,
      product_variant=self.variant,
      quantity=2
    )

    url = reverse(
      'cart-item-update',
      kwargs={'pk': item.id}
    )

    response = self.client.put(
      url,
      {'quantity': 5}
    )

    self.assertEqual(
      response.status_code,
      status.HTTP_200_OK
    )

    item.refresh_from_db()

    self.assertEqual(item.quantity, 5)

  def test_delete_cart_item(self):
    item = CartItem.objects.create(
      cart=self.cart,
      product_variant=self.variant,
      quantity=2
    )

    url = reverse(
      'cart-item-delete',
      kwargs={'pk': item.id}
    )

    response = self.client.delete(url)

    self.assertEqual(
      response.status_code,
      status.HTTP_200_OK
    )

    self.assertFalse(
      CartItem.objects.filter(id=item.id).exists()
    )

  def test_user_cannot_delete_another_users_item(self):
    another_user = User.objects.create_user(
      email='another@test.com',
      password='Test123456'
    )

    another_cart = Cart.objects.create(
      user=another_user
    )

    item = CartItem.objects.create(
      cart=another_cart,
      product_variant=self.variant,
      quantity=2
    )

    url = reverse(
      'cart-item-delete',
      kwargs={'pk': item.id}
    )

    response = self.client.delete(url)

    self.assertEqual(
      response.status_code,
      status.HTTP_404_NOT_FOUND
    )

    self.assertTrue(
      CartItem.objects.filter(id=item.id).exists()
    )

  def test_update_quantity_more_than_stock(self):
    item = CartItem.objects.create(
      cart=self.cart,
      product_variant=self.variant,
      quantity=2
    )

    url = reverse(
      'cart-item-update',
      kwargs={'pk': item.id}
    )

    response = self.client.put(
      url,
      {'quantity': 11}
    )

    self.assertEqual(
      response.status_code,
      status.HTTP_400_BAD_REQUEST
    )

    item.refresh_from_db()

    self.assertEqual(item.quantity, 2)

  def test_clear_cart(self):
    CartItem.objects.create(
      cart=self.cart,
      product_variant=self.variant,
      quantity=2
    )

    response = self.client.delete(
      reverse('cart-clear')
    )

    self.assertEqual(
      response.status_code,
      status.HTTP_200_OK
    )

    self.assertFalse(
      CartItem.objects.filter(
        cart=self.cart
      ).exists()
    )


class CartConcurrencyTests(TransactionTestCase):

  def setUp(self):
    self.user = User.objects.create_user(
      email='concurrent@test.com',
      password='TestPassword123'
    )

    self.category = Category.objects.create(
      name='Concurrent T-shirts',
      slug='concurrent-t-shirts'
    )

    self.product = Product.objects.create(
      name='Concurrent Black T-shirt',
      category=self.category,
      slug='concurrent-black-t-shirt',
      price=Decimal('250000'),
      is_active=True
    )

    self.variant = ProductVariant.objects.create(
      product=self.product,
      size='M',
      color='Black',
      stock=10
    )

    self.cart = Cart.objects.create(
      user=self.user
    )

    self.user_id = self.user.pk
    self.url = reverse('cart-add')
    self.barrier = Barrier(2)

  def add_to_cart_concurrently(self, user_id):
    close_old_connections()

    try:
      user = User.objects.get(pk=user_id)

      client = APIClient()
      client.force_authenticate(user=user)

      self.barrier.wait(timeout=15)

      response = client.post(
        self.url,
        {
          'product_variant': self.variant.pk,
          'quantity': 2
        },
        format='json'
      )

      return response.status_code

    finally:
      close_old_connections()

  @skipUnlessDBFeature('has_select_for_update')
  def test_two_concurrent_add_requests_update_same_cart_item(self):

    with ThreadPoolExecutor(max_workers=2) as executor:
      future1 = executor.submit(
        self.add_to_cart_concurrently,
        self.user_id
      )

      future2 = executor.submit(
        self.add_to_cart_concurrently,
        self.user_id
      )

      status1 = future1.result(timeout=30)
      status2 = future2.result(timeout=30)

    self.assertEqual(status1, status.HTTP_200_OK)
    self.assertEqual(status2, status.HTTP_200_OK)

    self.assertEqual(
      CartItem.objects.filter(
        cart=self.cart,
        product_variant=self.variant
      ).count(),
      1
    )

    item = CartItem.objects.get(
      cart=self.cart,
      product_variant=self.variant
    )

    self.assertEqual(item.quantity, 4)
