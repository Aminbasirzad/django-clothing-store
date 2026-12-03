from django.db import models
from django.db.models import Sum


class Category(models.Model):
  name = models.CharField(
    max_length=100,
    unique=True
  )

  slug = models.SlugField(
    unique=True
  )
  
  description = models.TextField(
    blank=True
  )

  created_at = models.DateTimeField(
    auto_now_add=True
  )

  updated_at = models.DateTimeField(
    auto_now=True
  )
    
  def __str__(self):
    return self.name



class Product(models.Model):
  name = models.CharField(
    max_length=150
  )

  category = models.ForeignKey(
    Category,
    on_delete=models.CASCADE,
    related_name='products'
  )

  slug = models.SlugField(
    unique=True
  )

  description = models.TextField(
    blank=True
  )

  price = models.DecimalField(
    decimal_places=2,
    max_digits=10
  )

  image = models.ImageField(upload_to='products/')

  is_active = models.BooleanField(
    default=True
  )

  created_at = models.DateTimeField(
    auto_now_add=True
  )

  updated_at = models.DateTimeField(
    auto_now=True
  )

  def __str__(self):
    return self.name

  @property
  def total_stock(self):
    result = self.variants.aggregate(
        total=Sum('stock')
  )
    return result['total'] or 0


class ProductVariant(models.Model):
  product = models.ForeignKey(
    Product,
    on_delete=models.CASCADE,
    related_name='variants'
  )

  size = models.CharField(
    max_length=50
  )

  color = models.CharField(
    max_length=50
  )

  stock = models.PositiveIntegerField(
    default=0
  )

  created_at = models.DateTimeField(auto_now_add=True)

  updated_at = models.DateTimeField(auto_now=True)

  class Meta:
    constraints = [
    models.UniqueConstraint(
        fields=[
          'product',
          'size',
          'color',
        ],
        name='unique_product_size_color'
    )
]