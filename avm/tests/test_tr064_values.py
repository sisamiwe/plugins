"""Values read from the device using TR-064."""

import unittest
from unittest import mock

from plugins.avm.tests.test_plugin_lifecycle import Item, create_device, create_plugin


class TestUnavailableValues(unittest.TestCase):
    def setUp(self):
        self.device = create_device(create_plugin())
        self.device._poll_data = mock.Mock()

    def test_unavailable_state_is_not_taken_for_false(self):
        for avm_data_type in ('wlanconfig', 'tam', 'deflection_enable', 'wan_is_connected', 'wps_active'):
            for data, expected in ((713, 713), (None, None), ('0', False)):
                with self.subTest(avm_data_type=avm_data_type, data=data):
                    self.device._poll_data.return_value = data
                    self.assertIs(self.device._poll_fritz_device(avm_data_type, 0), expected)

        self.device._poll_data.return_value = '1'
        self.assertIs(self.device._poll_fritz_device('wlanconfig', 0), True)

    def test_item_keeps_its_value(self):
        item = Item(True)
        for data, successful in ((713, False), (None, True)):
            with self.subTest(data=data):
                self.device._poll_data.return_value = data
                self.assertIs(self.device._update_item_value(item, 'wlanconfig', 0), successful)
        self.assertEqual(item.writes, [])

    def test_functions_return_none_instead_of_error_code(self):
        self.device._poll_data.return_value = 713
        for function in (self.device.get_wlan, self.device.get_tam, self.device.get_deflection):
            self.assertIsNone(function(0))

    def test_unknown_host_is_not_active(self):
        for data, expected in ((714, False), (None, False), ('0', False), ('1', True)):
            with self.subTest(data=data):
                self.device._poll_data.return_value = data
                self.assertIs(self.device.is_host_active('00:00:00:00:00:01'), expected)


if __name__ == '__main__':
    unittest.main()
