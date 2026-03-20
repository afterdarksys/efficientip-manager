import os
import requests
import json
import logging
from urllib.parse import urljoin

class SolidServerClient:
    def __init__(self, host, username, password, verify_ssl=True):
        self.base_url = f"https://{host}/rest/"
        self.auth = (username, password)
        self.verify_ssl = verify_ssl
        self.logger = logging.getLogger(__name__)

        if not self.verify_ssl:
            requests.packages.urllib3.disable_warnings()
            self.logger.warning("SSL Verification disabled. This is not recommended for production.")

    def _request(self, method, service, params=None, data=None):
        url = urljoin(self.base_url, service)
        
        # SOLIDserver often accepts parameters in query string or body depending on operation
        # This is a generic implementation wrapper
        try:
            response = requests.request(
                method,
                url,
                auth=self.auth,
                params=params,
                json=data,
                verify=self.verify_ssl,
                timeout=30
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.HTTPError as e:
            self.logger.error(f"HTTP Error: {e.response.text}")
            raise
        except requests.exceptions.RequestException as e:
            self.logger.error(f"Request Error: {e}")
            raise

    def get_dns_zones(self):
        # Example endpoint: dns_zone_list
        return self._request("GET", "dns_zone_list")

    def create_dns_zone(self, name, type="master"):
        params = {
            "name": name,
            "type": type
        }
        return self._request("POST", "dns_zone_add", params=params)
    
    def delete_dns_zone(self, name):
         params = {
            "name": name
        }
         return self._request("DELETE", "dns_zone_delete", params=params)

    # DHCP Scopes
    def get_dhcp_scopes(self):
        return self._request("GET", "dhcp_scope_list")

    def create_dhcp_scope(self, name, subnet, start, end):
        params = {
            "name": name,
            "subnet": subnet,
            "range_start": start,
            "range_end": end
        }
        return self._request("POST", "dhcp_scope_add", params=params)
    
    # IPAM
    def get_ipam_subnets(self):
         return self._request("GET", "ip_subnet_list")

