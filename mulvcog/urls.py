"""
URL routing for the devices app.
"""

from django.urls import path
from . import views

app_name = 'mulvcog'

urlpatterns = [
    # Dashboard & Home
    path('', views.dashboard, name='dashboard'),
    
    # Device CRUD
    path('mulvcog/', views.device_list, name='device_list'),
    path('mulvcog/create/', views.device_create, name='device_create'),
    path('mulvcog/<int:device_id>/', views.device_detail, name='device_detail'),
    path('mulvcog/<int:device_id>/edit/', views.device_edit, name='device_edit'),
    path('mulvcog/<int:device_id>/delete/', views.device_delete, name='device_delete'),
    
    # Configuration Generation
    path('mulvcog/<int:device_id>/generate/', views.generate_config, name='generate_config'),
    path('quick-generate/', views.generate_config_from_form, name='quick_generate'),
    
    # API Endpoint
    path('api/generate/', views.api_generate, name='api_generate'),
]