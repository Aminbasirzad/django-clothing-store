from django.contrib import admin
from .models import Order

@admin.register(Order)
class OrdersAdmin(admin.ModelAdmin):
  list_display = ['user', 'status', 'total_price', 'created_at', 'updated_at']