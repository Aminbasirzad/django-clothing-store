
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient

from cart.models import Cart, CartItem
from orders.models import Order, OrderItem
from products.models import Category, Product, ProductVariant

from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

from django.db import connection, close_old_connections
from django.test import TransactionTestCase
from django.test import skipUnlessDBFeature

User = get_user_model()


class OrderTests(TestCase):
  def setUp(self):
    self.client = APIClient()

    self.user = User.objects.create_user(
      email='test@example.com',
      password='TestPassword123'
    )

    self.category = Category.objects.create(
      name='T-Shirts',
      slug='t-shirts'
    )

    self.product = Product.objects.create(
      name='Black T-Shirt',
      category=self.category,
      slug='black-t-shirt',
      description='Black cotton t-shirt',
      price=Decimal('25.99'),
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

    self.cart_item = CartItem.objects.create(
      cart=self.cart,
      product_variant=self.variant,
      quantity=2
    )

    self.url = '/api/orders/create/'

    self.client.force_authenticate(
      user=self.user
    )

  def test_create_order_successfully(self):
    response = self.client.post(
      self.url,
      {},
      format='json'
    )

    self.assertEqual(response.status_code, 201)
    self.assertEqual(Order.objects.count(), 1)
    self.assertEqual(OrderItem.objects.count(), 1)

    order = Order.objects.get()

    self.assertEqual(order.user, self.user)
    self.assertEqual(order.status, Order.Status.PENDING)
    self.assertEqual(order.total_price, Decimal('51.98'))

    order_item = order.items.get()

    self.assertEqual(order_item.product_variant, self.variant)
    self.assertEqual(order_item.quantity, 2)
    self.assertEqual(order_item.price, Decimal('25.99'))

    self.variant.refresh_from_db()

    self.assertEqual(self.variant.stock, 8)
    self.assertFalse(self.cart.items.exists())

  def test_create_order_with_empty_cart(self):
    self.cart.items.all().delete()

    response = self.client.post(
      self.url,
      {},
      format='json'
    )

    self.assertEqual(response.status_code, 400)
    self.assertEqual(response.data['error'], 'Cart is empty')
    self.assertEqual(Order.objects.count(), 0)

  def test_create_order_without_authentication(self):
    self.client.force_authenticate(user=None)

    response = self.client.post(
      self.url,
      {},
      format='json'
    )

    self.assertEqual(response.status_code, 401)
    self.assertEqual(Order.objects.count(), 0)

  def test_create_order_with_insufficient_stock(self):
    self.variant.stock = 1
    self.variant.save()

    response = self.client.post(
      self.url,
      {},
      format='json'
    )

    self.assertEqual(response.status_code, 400)
    self.assertEqual(response.data['error'], 'Insufficient stock')
    self.assertEqual(Order.objects.count(), 0)

    self.variant.refresh_from_db()

    self.assertEqual(self.variant.stock, 1)
    self.assertTrue(self.cart.items.exists())

  def test_order_total_price_calculation(self):
    response = self.client.post(
      self.url,
      {},
      format='json'
    )

    self.assertEqual(response.status_code, 201)

    order = Order.objects.get()

    expected_total = self.product.price * self.cart_item.quantity

    self.assertEqual(order.total_price, expected_total)

  def test_order_item_saves_product_price(self):
    response = self.client.post(
      self.url,
      {},
      format='json'
    )

    self.assertEqual(response.status_code, 201)

    order_item = OrderItem.objects.get()

    self.assertEqual(order_item.price, Decimal('25.99'))

  def test_order_is_created_for_correct_user(self):
    response = self.client.post(
      self.url,
      {},
      format='json'
    )

    self.assertEqual(response.status_code, 201)

    order = Order.objects.get()

    self.assertEqual(order.user, self.user)

  def test_user_cannot_access_another_users_order(self):
    order = Order.objects.create(
      user=self.user,
      total_price=Decimal('51.98')
    )

    another_user = User.objects.create_user(
      email='another@example.com',
      password='AnotherPassword123'
    )

    self.client.force_authenticate(
      user=another_user
    )

    response = self.client.get(
      f'/api/orders/{order.id}/'
    )

    self.assertEqual(response.status_code, 404)



  def test_cancel_pending_order(self):
    order = Order.objects.create(
      user=self.user,
      total_price=Decimal('51.98')
    )

    response = self.client.post(
      f'/api/orders/{order.id}/cancel/'
    )

    self.assertEqual(response.status_code, 200)

    order.refresh_from_db()

    self.assertEqual(
      order.status,
      Order.Status.CANCELLED
    )


  def test_cancel_order_restores_stock(self):
    order = Order.objects.create(
      user=self.user,
      total_price=Decimal('51.98')
    )

    OrderItem.objects.create(
      order=order,
      product_variant=self.variant,
      quantity=2,
      price=Decimal('25.99')
    )

    self.variant.stock = 8
    self.variant.save()

    response = self.client.post(
      f'/api/orders/{order.id}/cancel/'
    )

    self.assertEqual(response.status_code, 200)

    self.variant.refresh_from_db()

    self.assertEqual(self.variant.stock, 10)



from rest_framework.test import APITestCase
from rest_framework import status
from django.contrib.auth import get_user_model
from django.urls import reverse

from orders.models import Order


User = get_user_model()


class UpdateOrderStatusTests(APITestCase):

  def setUp(self):
    self.admin = User.objects.create_user(
      email='admin@test.com',
      password='admin123',
      is_staff=True
    )

    self.customer = User.objects.create_user(
      email='customer@test.com',
      password='customer123'
    )

    self.order = Order.objects.create(
      user=self.customer,
      status=Order.Status.PENDING,
      total_price='100.00'
    )

    self.url = reverse(
      'order-status-update',
      kwargs={'pk': self.order.id}
    )

  def test_admin_can_update_order_status(self):
    self.client.force_authenticate(user=self.admin)

    response = self.client.patch(
      self.url,
      {'status': 'paid'},
      format='json'
    )

    self.assertEqual(
      response.status_code,
      status.HTTP_200_OK
    )

    self.order.refresh_from_db()

    self.assertEqual(
      self.order.status,
      Order.Status.PAID
    )

  def test_customer_cannot_update_order_status(self):
    self.client.force_authenticate(user=self.customer)

    response = self.client.patch(
      self.url,
      {'status': 'paid'},
      format='json'
    )

    self.assertEqual(
      response.status_code,
      status.HTTP_403_FORBIDDEN
    )

  def test_invalid_status_is_rejected(self):
    self.client.force_authenticate(user=self.admin)

    response = self.client.patch(
      self.url,
      {'status': 'unknown'},
      format='json'
    )

    self.assertEqual(
      response.status_code,
      status.HTTP_400_BAD_REQUEST
    )

  def test_invalid_status_transition_is_rejected(self):
    self.client.force_authenticate(user=self.admin)

    self.order.status = Order.Status.CANCELLED
    self.order.save()

    response = self.client.patch(
      self.url,
      {'status': 'paid'},
      format='json'
    )

    self.assertEqual(
      response.status_code,
      status.HTTP_400_BAD_REQUEST
    )

  def test_unauthenticated_user_cannot_update_order_status(self):
    response = self.client.patch(
      self.url,
      {'status': 'paid'},
      format='json'
    )

    self.assertEqual(
      response.status_code,
      status.HTTP_401_UNAUTHORIZED
    )



class OrderConcurrencyTests(TransactionTestCase):

  def setUp(self):
    self.user1 = User.objects.create_user(
      email='user1@example.com',
      password='TestPassword123'
    )

    self.user2 = User.objects.create_user(
      email='user2@example.com',
      password='TestPassword123'
    )

    category = Category.objects.create(
      name='Concurrency T-Shirts',
      slug='concurrency-t-shirts'
    )

    product = Product.objects.create(
      name='Concurrency T-Shirt',
      category=category,
      slug='concurrency-t-shirt',
      price=Decimal('25.99'),
      is_active=True
    )

    self.variant = ProductVariant.objects.create(
      product=product,
      size='M',
      color='Black',
      stock=1
    )

    self.cart1 = Cart.objects.create(
      user=self.user1
    )

    self.cart2 = Cart.objects.create(
      user=self.user2
    )

    CartItem.objects.create(
      cart=self.cart1,
      product_variant=self.variant,
      quantity=1
    )

    CartItem.objects.create(
      cart=self.cart2,
      product_variant=self.variant,
      quantity=1
    )

    self.user1_id = self.user1.pk
    self.user2_id = self.user2.pk

    self.barrier = Barrier(2)

  def create_order_concurrently(self, user_id):
    close_old_connections()

    try:
      user = User.objects.get(pk=user_id)

      client = APIClient()
      client.force_authenticate(user=user)

      self.barrier.wait(timeout=15)

      response = client.post(
        '/api/orders/create/',
        {},
        format='json'
      )

      return response.status_code

    finally:
      close_old_connections()

  @skipUnlessDBFeature('has_select_for_update')
  def test_two_users_cannot_buy_last_stock_simultaneously(self):

    with ThreadPoolExecutor(max_workers=2) as executor:
      future1 = executor.submit(
        self.create_order_concurrently,
        self.user1_id
      )

      future2 = executor.submit(
        self.create_order_concurrently,
        self.user2_id
      )

      status1 = future1.result(timeout=30)
      status2 = future2.result(timeout=30)

    self.assertCountEqual(
      [status1, status2],
      [201, 400]
    )

    self.variant.refresh_from_db()

    self.assertEqual(self.variant.stock, 0)
    self.assertEqual(Order.objects.count(), 1)
    self.assertEqual(OrderItem.objects.count(), 1)
