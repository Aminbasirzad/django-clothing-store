from django.db import models
from django.conf import settings
from products.models import ProductVariant
class Order(models.Model):
  user = models.ForeignKey(
    settings.AUTH_USER_MODEL,
    on_delete=models.CASCADE,
    related_name='orders'
  )

  class Status(models.TextChoices):
    PENDING = 'pending', 'Pending'
    PAID = 'paid', 'Paid'
    SHIPPED = 'shipped', 'Shipped'
    DELIVERED = 'delivered', 'Delivered'
    CANCELLED = 'cancelled', 'Cancelled'

  status = models.CharField(
    max_length=20,
    choices=Status.choices,
    default=Status.PENDING
  )

  total_price = models.DecimalField(
    max_digits=12,
    decimal_places=2,
    default=0
  )

  created_at = models.DateTimeField(auto_now_add=True)
  updated_at = models.DateTimeField(auto_now=True)

  def __str__(self):
    return f"Order #{self.id} - {self.user.email}"


class OrderItem(models.Model):
  order = models.ForeignKey(
    Order,
    on_delete=models.CASCADE,
    related_name='items'
  )

  product_variant = models.ForeignKey(
    ProductVariant,
    on_delete=models.PROTECT
  )

  quantity = models.PositiveIntegerField(default=1)

  price = models.DecimalField(
    max_digits=10,
    decimal_places=2
  )

  def __str__(self):
    return f"Order #{self.order.id} - Quantity: {self.quantity}"