"""
Jinja2 template engine for configuration generation.
Alternative to hardcoded generators - uses template files.
"""

from jinja2 import Environment, FileSystemLoader, select_autoescape
from pathlib import Path

class TemplateEngine:
    """
    Handles Jinja2 template loading and rendering.
    """
    
    def __init__(self):
        """Initialize Jinja2 environment with template directory."""
        template_dir = Path(__file__).parent.parent / 'templates' / 'mulvcog' / 'vendor_templates'
        
        self.env = Environment(
            loader=FileSystemLoader(template_dir),
            autoescape=select_autoescape(['html', 'xml']),
            trim_blocks=True,
            lstrip_blocks=True
        )
        
        # Add custom filters
        self.env.filters['to_cisco_netmask'] = self._to_cisco_netmask
        self.env.filters['to_juniper_interface'] = self._to_juniper_interface
    
    def render_config(self, template_name, context):
        """
        Render a template with the given context.
        
        Args:
            template_name: Name of template file (e.g., 'cisco_base.j2')
            context: Dictionary of variables to pass to template
        
        Returns:
            Rendered configuration string
        """
        try:
            template = self.env.get_template(template_name)
            return template.render(**context)
        except Exception as e:
            return f"! Template Error: {str(e)}"
    
    def _to_cisco_netmask(self, cidr):
        """Jinja2 filter: Convert CIDR to Cisco netmask."""
        mask = (0xffffffff >> (32 - int(cidr))) << (32 - int(cidr))
        return f"{(mask >> 24) & 0xff}.{(mask >> 16) & 0xff}.{(mask >> 8) & 0xff}.{mask & 0xff}"
    
    def _to_juniper_interface(self, cisco_interface):
        """Jinja2 filter: Convert Cisco interface to Juniper format."""
        if 'gigabitethernet' in cisco_interface.lower():
            parts = cisco_interface.lower().replace('gigabitethernet', '').split('/')
            return f"ge-0/{parts[0]}/{parts[1]}"
        return cisco_interface


# Singleton instance
template_engine = TemplateEngine()