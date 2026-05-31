"""
Arista EOS configuration generator (similar to Cisco but with EOS optimizations).
"""

from .base_generator import BaseConfigGenerator

class AristaConfigGenerator(BaseConfigGenerator):
    """
    Generates Arista EOS-style configuration commands.
    Arista is similar to Cisco but with modern enhancements.
    """
    
    def __init__(self):
        super().__init__()
        self.vendor_name = "arista"
        self.file_extension = ".cfg"
    
    def generate_interface_config(self, interface_name, interface_data):
        """
        Generate Arista interface configuration.
        
        Arista uses similar syntax to Cisco but with 'Ethernet' naming.
        Example:
            interface Ethernet1
             description Uplink_to_ISP
             ip address 192.168.1.1/24
             no shutdown
        """
        lines = []
        
        # Arista uses 'Ethernet' instead of 'GigabitEthernet'
        arista_iface = self._convert_interface_name(interface_name)
        
        lines.append(f"interface {arista_iface}")
        
        if interface_data.get('description'):
            lines.append(f" description {interface_data['description']}")
        
        # Arista supports CIDR notation directly
        if interface_data.get('ip'):
            lines.append(f" ip address {interface_data['ip']}")
        
        if interface_data.get('vlan'):
            lines.append(f" switchport access vlan {interface_data['vlan']}")
            lines.append(f" switchport mode access")
        
        if not interface_data.get('disabled', False):
            lines.append(f" no shutdown")
        
        return "\n".join(lines)
    
    def generate_vlan_config(self, vlan_list):
        """
        Generate Arista VLAN configuration.
        Same as Cisco but with 'vlan' command.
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
        Generate Arista routing configuration.
        Handles both dictionary and list inputs safely.
        """
        lines = ["! Routing Configuration"]
        
        if not routing_data:
            return "! No routing configured"
        
        if isinstance(routing_data, list):
            if not routing_data:
                return "! No routing configured"
            elif len(routing_data) == 1 and isinstance(routing_data[0], dict):
                routing_data = routing_data[0]
            else:
                return "! Routing data format not supported"
        
        if routing_data.get('ospf'):
            ospf = routing_data['ospf']
            process_id = ospf.get('process_id', 1)
            lines.append(f"router ospf {process_id}")
            
            networks = ospf.get('networks', [])
            if isinstance(networks, dict):
                networks = [networks]
            
            for network in networks:
                if isinstance(network, dict):
                    network_addr = network.get('network', '0.0.0.0')
                    area = network.get('area', 0)
                    lines.append(f" network {network_addr} area {area}")
            lines.append("!")
        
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
        
        if routing_data.get('static'):
            static_routes = routing_data['static']
            if isinstance(static_routes, dict):
                static_routes = [static_routes]
            for route in static_routes:
                if isinstance(route, dict):
                    dest = route.get('destination', '0.0.0.0/0')
                    next_hop = route.get('next_hop', '0.0.0.0')
                    lines.append(f"ip route {dest} {next_hop}")
        
        return "\n".join(lines)
    
    def generate_full_config(self, device):
        """
        Generate complete Arista device configuration.
        """
        lines = [
            "!",
            f"! Device: {device.name}",
            f"! Model: {device.model}",
            "!",
            "",
            f"hostname {device.name}",
            "",
            "! Management Configuration",
            f"ip route 0.0.0.0/0 {device.mgmt_ip}",
            "",
        ]
        
        if device.vlans:
            lines.append(self.generate_vlan_config(device.vlans))
            lines.append("")
        
        lines.append("! Interface Configuration")
        if device.interfaces:
            for iface_name, iface_data in device.interfaces.items():
                lines.append(self.generate_interface_config(iface_name, iface_data))
                lines.append("!")
        else:
            lines.append("! No interfaces configured")
        
        lines.append("")
        
        if device.routing:
            lines.append(self.generate_routing_config(device.routing))
        
        lines.append("")
        lines.append("write memory")
        
        full_config = "\n".join(lines)
        return self.format_output(full_config, include_timestamp=True)
    
    def _convert_interface_name(self, cisco_name):
        """
        Convert Cisco interface naming to Arista.
        Arista uses simple Ethernet numbering.
        
        Examples:
            GigabitEthernet0/1 -> Ethernet1
            Ethernet1/2 -> Ethernet2
        """
        name_lower = cisco_name.lower()
        
        if 'gigabitethernet' in name_lower:
            parts = name_lower.replace('gigabitethernet', '').split('/')
            # Gi0/1 -> Ethernet1, Gi1/2 -> Ethernet2
            slot = int(parts[0]) if parts[0] else 0
            port = int(parts[1])
            return f"Ethernet{slot * 10 + port}"
        elif 'ethernet' in name_lower:
            parts = name_lower.replace('ethernet', '').split('/')
            return f"Ethernet{parts[-1]}"
        else:
            return name_lower