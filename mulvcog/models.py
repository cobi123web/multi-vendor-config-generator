from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator

# Create your models here.
class Vendor(models.Model):
    """
    Represents a network equipment vendor.
    """
    name = models.CharField(max_length=50, unique=True)
    code = models.CharField(max_length=20, unique=True)  # cisco, juniper, arista
    description = models.TextField(blank=True)
    
    def __str__(self):
        return self.name
    
    class Meta:
        ordering = ['name']


class Device(models.Model):
    """
    Represents a network device with its configuration parameters.
    """
    # Basic Information
    name = models.CharField(max_length=100, unique=True, help_text="Device hostname")
    vendor = models.ForeignKey(Vendor, on_delete=models.CASCADE, related_name='devices')
    model = models.CharField(max_length=50, help_text="Device model number")
    
    # Network Information
    mgmt_ip = models.GenericIPAddressField(help_text="Management IP address")
    loopback_ip = models.GenericIPAddressField(null=True, blank=True, help_text="Loopback IP")
    
    # Configuration Data (stored as JSON for flexibility)
    interfaces = models.JSONField(default=dict, help_text="Interface configurations")
    vlans = models.JSONField(default=list, help_text="VLAN configurations")
    routing = models.JSONField(default=dict, help_text="Routing protocol configs")
    
    # System Information
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.CharField(max_length=100, blank=True)
    
    def __str__(self):
        return f"{self.name} ({self.vendor.name})"
    
    class Meta:
        ordering = ['name']
        verbose_name = "Network Device"
        verbose_name_plural = "Network devices"