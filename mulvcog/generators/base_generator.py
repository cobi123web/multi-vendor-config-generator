"""
Abstract base class for all vendor-specific configuration generators.
"""

from abc import ABC, abstractmethod

class BaseConfigGenerator(ABC):
    """
    Abstract base class defining the interface for configuration generation.
    All vendor generators must inherit from this class.
    """
    
    def __init__(self):
        """Initialize the generator with vendor-specific settings."""
        self.vendor_name = None
        self.file_extension = ".txt"
    
    @abstractmethod
    def generate_interface_config(self, interface_name, interface_data):
        """
        Generate configuration for a single interface.
        
        Args:
            interface_name: Name of the interface (e.g., 'GigabitEthernet0/1')
            interface_data: Dictionary with keys like 'ip', 'description', 'vlan'
        
        Returns:
            String containing vendor-specific interface configuration
        """
        pass
    
    @abstractmethod
    def generate_vlan_config(self, vlan_list):
        """
        Generate configuration for VLANs.
        
        Args:
            vlan_list: List of dictionaries with 'id' and 'name' keys
        
        Returns:
            String containing vendor-specific VLAN configuration
        """
        pass
    
    @abstractmethod
    def generate_routing_config(self, routing_data):
        """
        Generate routing protocol configuration.
        
        Args:
            routing_data: Dictionary with 'ospf', 'bgp', 'static' keys
        
        Returns:
            String containing vendor-specific routing configuration
        """
        pass
    
    @abstractmethod
    def generate_full_config(self, device):
        """
        Generate complete device configuration.
        
        Args:
            device: Device model instance with all fields populated
        
        Returns:
            Complete configuration string
        """
        pass
    
    def format_output(self, config_string, include_timestamp=True):
        """
        Format the final output with headers and timestamps.
        
        Args:
            config_string: Raw configuration string
            include_timestamp: Whether to add timestamp header
        
        Returns:
            Formatted configuration string
        """
        output = []
        
        if include_timestamp:
            from datetime import datetime
            output.append(f"# Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            output.append(f"# Generator: Multi-Vendor Config Tool")
            output.append("")
        
        output.append(config_string)
        
        return "\n".join(output)