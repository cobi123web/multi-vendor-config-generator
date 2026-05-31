"""
Views (controllers) for handling HTTP requests and generating responses.
"""

from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.http import HttpResponse, JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .models import Device, Vendor
from .forms import DeviceForm, ConfigGenerateForm
from .generators.cisco_generator import CiscoConfigGenerator
from .generators.juniper_generator import JuniperConfigGenerator
from .generators.arista_generator import AristaConfigGenerator
import json

# Generator mapping
GENERATORS = {
    'cisco': CiscoConfigGenerator(),
    'juniper': JuniperConfigGenerator(),
    'arista': AristaConfigGenerator(),
}

def dashboard(request):
    """
    Home page dashboard showing statistics.
    """
    total_mulvcog = Device.objects.count()
    vendors = Vendor.objects.all()
    
    device_count_by_vendor = {}
    for vendor in vendors:
        device_count_by_vendor[vendor.name] = Device.objects.filter(vendor=vendor).count()
    
    context = {
        'total_mulvcog': total_mulvcog,
        'vendor_count': vendors.count(),
        'device_count_by_vendor': device_count_by_vendor,
        'recent_mulvcog': Device.objects.all()[:5],
    }
    return render(request, 'mulvcog/dashboard.html', context)


def device_list(request):
    """
    Display list of all mulvcog.
    """
    mulvcog = Device.objects.all()
    return render(request, 'mulvcog/device_list.html', {'mulvcog': mulvcog})


def device_create(request):
    """
    Create a new network device.
    """
    if request.method == 'POST':
        form = DeviceForm(request.POST)
        if form.is_valid():
            device = form.save(commit=False)
            # Parse JSON fields
            if request.POST.get('interfaces'):
                try:
                    device.interfaces = json.loads(request.POST['interfaces'])
                except json.JSONDecodeError:
                    messages.error(request, 'Invalid JSON for interfaces')
                    return render(request, 'mulvcog/device_form.html', {'form': form})
            
            if request.POST.get('vlans'):
                try:
                    device.vlans = json.loads(request.POST['vlans'])
                except json.JSONDecodeError:
                    messages.error(request, 'Invalid JSON for VLANs')
                    return render(request, 'mulvcog/device_form.html', {'form': form})
            
            if request.POST.get('routing'):
                try:
                    device.routing = json.loads(request.POST['routing'])
                except json.JSONDecodeError:
                    messages.error(request, 'Invalid JSON for routing')
                    return render(request, 'mulvcog/device_form.html', {'form': form})
            
            device.save()
            messages.success(request, f'Device {device.name} created successfully!')
            return redirect('mulvcog:device_detail', device_id=device.id)
    else:
        form = DeviceForm()
    
    return render(request, 'mulvcog/device_form.html', {'form': form, 'title': 'Create Device'})


def device_detail(request, device_id):
    """
    Display details of a single device.
    """
    device = get_object_or_404(Device, id=device_id)
    return render(request, 'mulvcog/device_detail.html', {'device': device})


def device_edit(request, device_id):
    """
    Edit an existing device.
    """
    device = get_object_or_404(Device, id=device_id)
    
    if request.method == 'POST':
        form = DeviceForm(request.POST, instance=device)
        if form.is_valid():
            device = form.save(commit=False)
            
            # Parse JSON fields
            if request.POST.get('interfaces'):
                try:
                    device.interfaces = json.loads(request.POST['interfaces'])
                except json.JSONDecodeError:
                    messages.error(request, 'Invalid JSON for interfaces')
                    return render(request, 'mulvcog/device_form.html', {'form': form, 'device': device})
            
            if request.POST.get('vlans'):
                try:
                    device.vlans = json.loads(request.POST['vlans'])
                except json.JSONDecodeError:
                    messages.error(request, 'Invalid JSON for VLANs')
                    return render(request, 'mulvcog/device_form.html', {'form': form, 'device': device})
            
            if request.POST.get('routing'):
                try:
                    device.routing = json.loads(request.POST['routing'])
                except json.JSONDecodeError:
                    messages.error(request, 'Invalid JSON for routing')
                    return render(request, 'mulvcog/device_form.html', {'form': form, 'device': device})
            
            device.save()
            messages.success(request, f'Device {device.name} updated successfully!')
            return redirect('mulvcog:device_detail', device_id=device.id)
    else:
        # Pre-populate form with existing JSON data
        initial_data = {
            'interfaces': json.dumps(device.interfaces, indent=2),
            'vlans': json.dumps(device.vlans, indent=2),
            'routing': json.dumps(device.routing, indent=2),
        }
        form = DeviceForm(instance=device, initial=initial_data)
    
    return render(request, 'mulvcog/device_form.html', {'form': form, 'title': 'Edit Device', 'device': device})


def device_delete(request, device_id):
    """
    Delete a device.
    """
    device = get_object_or_404(Device, id=device_id)
    
    if request.method == 'POST':
        device_name = device.name
        device.delete()
        messages.success(request, f'Device {device_name} deleted!')
        return redirect('mulvcog:device_list')
    
    return render(request, 'mulvcog/device_confirm_delete.html', {'device': device})


def generate_config(request, device_id):
    """
    Generate configuration for a specific device.
    """
    device = get_object_or_404(Device, id=device_id)
    vendor_code = device.vendor.code.lower()
    
    # Get generator based on vendor
    generator = GENERATORS.get(vendor_code)
    
    if not generator:
        messages.error(request, f'No generator available for {device.vendor.name}')
        return redirect('device_detail', device_id=device.id)
    
    # Generate configuration
    config_text = generator.generate_full_config(device)
    
    # Handle download request
    if request.GET.get('download') == 'true':
        response = HttpResponse(config_text, content_type='text/plain')
        response['Content-Disposition'] = f'attachment; filename="{device.name}_{vendor_code}_config{generator.file_extension}"'
        return response
    
    # Show preview
    context = {
        'device': device,
        'config': config_text,
        'vendor': device.vendor.name,
    }
    return render(request, 'mulvcog/config_preview.html', context)


def generate_config_from_form(request):
    """
    Generate configuration using form input (without saving to database).
    """
    if request.method == 'POST':
        form = ConfigGenerateForm(request.POST)
        vendor_code = request.POST.get('vendor')
        device_data = {
            'name': request.POST.get('name'),
            'model': request.POST.get('model'),
            'mgmt_ip': request.POST.get('mgmt_ip'),
            'interfaces': json.loads(request.POST.get('interfaces', '{}')),
            'vlans': json.loads(request.POST.get('vlans', '[]')),
            'routing': json.loads(request.POST.get('routing', '{}')),
        }
        
        # Create a dummy device object
        class DummyDevice:
            pass
        
        device = DummyDevice()
        for key, value in device_data.items():
            setattr(device, key, value)
        
        generator = GENERATORS.get(vendor_code)
        if generator:
            config = generator.generate_full_config(device)
            
            if request.POST.get('format') == 'cfg':
                response = HttpResponse(config, content_type='text/plain')
                response['Content-Disposition'] = f'attachment; filename="config_{vendor_code}.cfg"'
                return response
            
            return render(request, 'mulvcog/config_preview.html', {'config': config, 'device': device_data})
    
    form = ConfigGenerateForm()
    vendors = Vendor.objects.all()
    return render(request, 'mulvcog/quick_generate.html', {'form': form, 'vendors': vendors})


def api_generate(request):
    """
    REST API endpoint for configuration generation.
    Accepts JSON and returns generated config.
    """
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            vendor = data.get('vendor')
            device_data = data.get('device')
            
            generator = GENERATORS.get(vendor)
            if not generator:
                return JsonResponse({'error': 'Invalid vendor'}, status=400)
            
            # Create dummy device
            class DummyDevice:
                pass
            
            device = DummyDevice()
            for key, value in device_data.items():
                setattr(device, key, value)
            
            config = generator.generate_full_config(device)
            
            return JsonResponse({
                'success': True,
                'config': config,
                'vendor': vendor
            })
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)
    
    return JsonResponse({'error': 'Method not allowed'}, status=405)