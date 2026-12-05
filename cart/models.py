from django.db import models
from products.models import ProductVariant
from django.conf import settings

# Create your models here.
class Cart(models.Model):
  user = models.OneToOneField(
    settings.AUTH_USER_MODEL,
    on_delete=models.CASCADE,
    related_name='cart'
  )

  created_at = models.DateTimeField(auto_now_add=True)

  updated_at = models.DateTimeField(auto_now=True)

  def __str__(self):
    return self.user.email


class CartItem(models.Model):
  cart = models.ForeignKey(
    Cart,
    on_delete=models.CASCADE,
    related_name='items'
  )

  product_variant = models.ForeignKey(
    ProductVariant,
    on_delete=models.CASCADE,
    related_name='cart_items'
  )

  quantity = models.PositiveIntegerField(
    default=1
  )

  created_at = models.DateTimeField(auto_now_add=True)

  updated_at = models.DateTimeField(auto_now=True)

  class Meta:
    constraints = [
      models.UniqueConstraint(
        fields=['cart', 'product_variant'],
        name='unique_cart_product_variant'
      )
    ]

  def __str__(self):
    return f"{self.product_variant} - {self.quantity}"