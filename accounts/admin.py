from django.contrib import admin
from .models import User
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

@admin.register(User)
class UserAdmin(BaseUserAdmin):
  list_display = ('email', 'first_name', 'last_name', 'is_active', 'is_staff', )

  ordering = ('email',)

  search_fields = ('email', 'first_name', 'last_name')

  list_filter = ('is_active', 'is_staff')

  fieldsets = (
    (None, {'fields': ('email', 'password')}),
    ('Personal info', {'fields': ('first_name', 'last_name')}),
    ('Permissions', {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
  )

  add_fieldsets = (
      (None, {
        'classes': ('wide',),
        'fields': ('email', 'first_name', 'last_name', 'password1', 'password2', 'is_staff', 'is_active'),
    }),
  )