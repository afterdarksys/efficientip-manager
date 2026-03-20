import unittest
from unittest.mock import patch, Mock
from efficientip_manager.api import SolidServerClient

class TestApiClient(unittest.TestCase):
    def setUp(self):
        self.client = SolidServerClient("eip.example.com", "user", "pass", verify_ssl=True)

    @patch('efficientip_manager.api.requests.request')
    def test_get_dns_zones(self, mock_request):
        mock_response = Mock()
        mock_response.json.return_value = [{"name": "example.com", "id": "1"}]
        mock_response.raise_for_status.return_value = None
        mock_request.return_value = mock_response

        zones = self.client.get_dns_zones()
        self.assertEqual(len(zones), 1)
        self.assertEqual(zones[0]['name'], "example.com")
        
        # Verify call args
        args, kwargs = mock_request.call_args
        self.assertEqual(kwargs['params'], None)
        self.assertIn('rest/dns_zone_list', args[1])

    @patch('efficientip_manager.api.requests.request')
    def test_create_dns_zone(self, mock_request):
        mock_response = Mock()
        mock_response.json.return_value = {"status": "success"}
        mock_response.raise_for_status.return_value = None
        mock_request.return_value = mock_response

        self.client.create_dns_zone("test.com")
        
        args, kwargs = mock_request.call_args
        self.assertEqual(kwargs['params']['name'], "test.com")
        self.assertEqual(args[0], "POST")

if __name__ == '__main__':
    unittest.main()
