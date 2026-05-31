"""
Cisco IOS configuration generator.
"""

from .base_generator import BaseConfigGenerator

class CiscoConfigGenerator(BaseConfigGenerator):
    """
    Generates Cisco IOS-style configuration commands.
    """
    
    def __init__(self):
        super().__init__()
        self.vendor_name = "cisco"
        self.file_extension = ".cfg"
    
    def generate_interface_config(self, interface_name, interface_data):
        """
        Generate Cisco interface configuration.
        
        Example output:
            interface GigabitEthernet0/1
             description Uplink_to_ISP
             ip address 192.168.1.1 255.255.255.0
             no shutdown
        """
        lines = []
        
        # Interface header
        lines.append(f"interface {interface_name}")
        
        # Description
        if interface_data.get('description'):
            lines.append(f" description {interface_data['description']}")
        
        # IP address (convert CIDR to netmask)
        if interface_data.get('ip'):
            ip, cidr = interface_data['ip'].split('/')
            netmask = self._cidr_to_netmask(int(cidr))
            lines.append(f" ip address {ip} {netmask}")
        
        # VLAN (for switchports)
        if interface_data.get('vlan'):
            lines.append(f" switchport access vlan {interface_data['vlan']}")
            lines.append(f" switchport mode access")
        
        # Enable interface (Cisco uses 'no shutdown')
        if not interface_data.get('disabled', False):
            lines.append(f" no shutdown")
        
        return "\n".join(lines)
    
    def generate_vlan_config(self, vlan_list):
        """
        Generate Cisco VLAN configuration.
        
        Example output:
            vlan 100
             name DATA
            vlan 200
             name VOICE
        """
        if not vlan_list:
            return "! No VLANs configured"
        
        lines = ["! VLAN Configuration"]
        
        for vlan in vlan_list:
            lines.append(f"vlan {vlan['id']}")
            lines.append(f" name {vlan['name']}")
            lines.append("!")
        
        return "\n".join(lines)
    
    def generate_routing_config(self, routing_data):
        """
        Generate Cisco routing protocol configuration.
        Handles both dictionary and list inputs safely.
        """
        lines = ["! Routing Configuration"]
        
        # If routing_data is None or empty, return early
        if not routing_data:
            return "! No routing configured"
        
        # If routing_data is a list, convert to dict or skip
        if isinstance(routing_data, list):
            # If it's an empty list, no routing
            if not routing_data:
                return "! No routing configured"
            # Try to convert list to dict if it has one item
            elif len(routing_data) == 1 and isinstance(routing_data[0], dict):
                routing_data = routing_data[0]
            else:
                return "! Routing data format not supported (expected dict, got list)"
        
        # OSPF Configuration
        if routing_data.get('ospf'):
            ospf = routing_data['ospf']
            process_id = ospf.get('process_id', 1)
            lines.append(f"router ospf {process_id}")
            
            # Handle both list and dict for networks
            networks = ospf.get('networks', [])
            if isinstance(networks, dict):
                networks = [networks]
            
            for network in networks:
                if isinstance(network, dict):
                    ip = network.get('network', '0.0.0.0')
                    mask = network.get('mask', '255.255.255.0')
                    area = network.get('area', 0)
                    ip, wildcard = self._calculate_wildcard(ip, mask)
                    lines.append(f" network {ip} {wildcard} area {area}")
            lines.append("!")
        
        # BGP Configuration
        if routing_data.get('bgp'):
            bgp = routing_data['bgp']
            as_number = bgp.get('as', 65001)
            lines.append(f"router bgp {as_number}")
            
            neighbors = bgp.get('neighbors', [])
            if isinstance(neighbors, dict):
                neighbors = [neighbors]
            
            for neighbor in neighbors:
                if isinstance(neighbor, dict):
                    lines.append(f" neighbor {neighbor.get('ip', '0.0.0.0')} remote-as {neighbor.get('as', 65000)}")
            lines.append("!")
        
        # Static Routes
        if routing_data.get('static'):
            static_routes = routing_data['static']
            if isinstance(static_routes, dict):
                static_routes = [static_routes]
            
            for route in static_routes:
                if isinstance(route, dict):
                    destination = route.get('destination', '0.0.0.0/0')
                    next_hop = route.get('next_hop', '0.0.0.0')
                    if '/' in destination:
                        dest, cidr = destination.split('/')
                        netmask = self._cidr_to_netmask(int(cidr))
                        lines.append(f"ip route {dest} {netmask} {next_hop}")
                    else:
                        lines.append(f"ip route {destination} {next_hop}")
        
        return "\n".join(lines)
    
    def generate_full_config(self, device):
        """
        Generate complete Cisco device configuration.
        """
        lines = [
            "!",
            f"! Device: {device.name}",
            f"! Model: {device.model}",
            "!",
            "",
            "hostname " + device.name,
            "",
            "! Management Configuration",
            f"ip default-gateway {device.mgmt_ip}",
            "",
        ]
        
        # VLANs
        if device.vlans:
            lines.append(self.generate_vlan_config(device.vlans))
            lines.append("")
        
        # Interfaces
        lines.append("! Interface Configuration")
        if device.interfaces:
            for iface_name, iface_data in device.interfaces.items():
                lines.append(self.generate_interface_config(iface_name, iface_data))
                lines.append("!")
        else:
            lines.append("! No interfaces configured")
        
        lines.append("")
        
        # Routing
        if device.routing:
            lines.append(self.generate_routing_config(device.routing))
        
        lines.append("")
        lines.append("end")
        
        full_config = "\n".join(lines)
        return self.format_output(full_config, include_timestamp=True)
    
    # Helper methods
    def _cidr_to_netmask(self, cidr):
        """Convert CIDR prefix length to dotted decimal netmask."""
        mask = (0xffffffff >> (32 - cidr)) << (32 - cidr)
        return f"{(mask >> 24) & 0xff}.{(mask >> 16) & 0xff}.{(mask >> 8) & 0xff}.{mask & 0xff}"
    
    def _calculate_wildcard(self, network, mask):
        """Calculate wildcard mask from network and subnet mask."""
        mask_parts = mask.split('.')
        wildcard = '.'.join(str(255 - int(part)) for part in mask_parts)
        return network, wildcard