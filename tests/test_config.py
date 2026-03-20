import unittest
import yaml
import tempfile
import os
from efficientip_manager.config_loader import load_config
from efficientip_manager.schema import EIPConfig

class TestConfigLoader(unittest.TestCase):
    def setUp(self):
        self.valid_yaml = """
version: "1.0"
dns:
  - name: example.com
    type: master
    records:
      - name: www
        type: A
        value: 192.168.1.10
dhcp:
  - name: Office
    subnet: 10.0.0.0/24
    range_start: 10.0.0.100
    range_end: 10.0.0.200
"""
        self.invalid_yaml = """
version: "1.0"
dns:
  - type: master
    # Missing name
"""
    
    def test_valid_config(self):
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            f.write(self.valid_yaml)
            path = f.name
        
        try:
            config = load_config(path)
            self.assertIsInstance(config, EIPConfig)
            self.assertEqual(config.dns_zones[0].name, "example.com")
            self.assertEqual(str(config.dhcp_scopes[0].subnet), "10.0.0.0/24")
        finally:
            os.remove(path)

    def test_invalid_config(self):
         with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            f.write(self.invalid_yaml)
            path = f.name
         
         try:
            with self.assertRaises(ValueError):
                load_config(path)
         finally:
             os.remove(path)

if __name__ == '__main__':
    unittest.main()
