"""
Django admin interface configuration.
"""

from django.contrib import admin
from .models import Vendor, Device

@admin.register(Vendor)
class VendorAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'description']
    search_fields = ['name', 'code']


@admin.register(Device)
class DeviceAdmin(admin.ModelAdmin):
    list_display = ['name', 'vendor', 'model', 'mgmt_ip', 'created_at']
    list_filter = ['vendor', 'created_at']
    search_fields = ['name', 'model', 'mgmt_ip']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'vendor', 'model')
        }),
        ('Network Information', {
            'fields': ('mgmt_ip', 'loopback_ip')
        }),
        ('Configuration', {
            'fields': ('interfaces', 'vlans', 'routing'),
            'classes': ('wide',)
        }),
        ('Audit', {
            'fields': ('created_at', 'updated_at', 'created_by'),
            'classes': ('collapse',)
        }),
    )