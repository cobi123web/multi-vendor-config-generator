"""
Web forms for creating and editing devices.
"""

from django import forms
from .models import Device, Vendor

class DeviceForm(forms.ModelForm):
    """
    Form for creating/editing network devices.
    """
    
    # Sample interface configuration helper
    interface_sample = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={'rows': 3, 'class': 'form-control'}),
        help_text="Example: {'GigabitEthernet0/1': {'ip': '192.168.1.1/24', 'description': 'Uplink'}}"
    )
    
    class Meta:
        model = Device
        fields = ['name', 'vendor', 'model', 'mgmt_ip', 'loopback_ip', 'interfaces', 'vlans', 'routing']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'core-router-01'}),
            'vendor': forms.Select(attrs={'class': 'form-select'}),
            'model': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'ASR-1001'}),
            'mgmt_ip': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '192.168.1.1'}),
            'loopback_ip': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '10.0.0.1/32'}),
            'interfaces': forms.Textarea(attrs={'rows': 5, 'class': 'form-control font-monospace'}),
            'vlans': forms.Textarea(attrs={'rows': 4, 'class': 'form-control font-monospace'}),
            'routing': forms.Textarea(attrs={'rows': 4, 'class': 'form-control font-monospace'}),
        }
        help_texts = {
            'interfaces': 'JSON format: {"interface_name": {"ip": "x.x.x.x/x", "description": "text"}}',
            'vlans': 'JSON list format: [{"id": 100, "name": "DATA"}, {"id": 200, "name": "VOICE"}]',
            'routing': 'JSON format: {"ospf": {"area": 0}, "bgp": {"as": 65001}}',
        }
    
    def clean_name(self):
        """Validate device name format."""
        name = self.cleaned_data.get('name')
        if ' ' in name:
            raise forms.ValidationError("Device name cannot contain spaces")
        return name


class ConfigGenerateForm(forms.Form):
    """
    Form for generating configuration with additional options.
    """
    FORMAT_CHOICES = [
        ('txt', 'Text (.txt)'),
        ('cfg', 'Config (.cfg)'),
        ('set', 'JunOS Set Format'),
    ]
    
    output_format = forms.ChoiceField(choices=FORMAT_CHOICES, initial='txt')
    include_timestamp = forms.BooleanField(required=False, initial=True)
    include_comments = forms.BooleanField(required=False, initial=True)