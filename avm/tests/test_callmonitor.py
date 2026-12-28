"""Connection and events of the call monitor."""

import unittest

from plugins.avm import Callmonitor
from plugins.avm.tests.test_plugin_lifecycle import Item, create_plugin

INCOMING_CALL = ('RING;0;0891234567;1234;SIP0;', 'CONNECT;0;10;0891234567;', 'DISCONNECT;0;5;')
OUTGOING_CALL = ('CALL;1;10;1234;0891234567;SIP0;', 'CONNECT;1;10;0891234567;', 'DISCONNECT;1;5;')


class TestEvents(unittest.TestCase):
    def create_monitor(self, callback=lambda number: number, **monitor_item_types):
        """Create a call monitor without connection having items by avm_data_type"""
        plugin = create_plugin()
        self.items = {avm_data_type: Item(None) for avm_data_type in monitor_item_types}
        configs = {
            self.items[avm_data_type]: {'avm_data_type': avm_data_type, 'monitor_item_type': monitor_item_type}
            for avm_data_type, monitor_item_type in monitor_item_types.items()
        }
        plugin.get_item_config = configs.get
        plugin.get_item_list = lambda filter_key, filter_value: [
            item for item, config in configs.items() if config.get(filter_key) == filter_value
        ]
        monitor = object.__new__(Callmonitor)
        monitor._plugin_instance = plugin
        monitor.logger = plugin.logger
        monitor.debug_log = False
        monitor._callback = callback
        monitor._call_monitor_incoming_filter = ''
        monitor._call_incoming_cid = monitor._call_outgoing_cid = None
        monitor._call_active = {'incoming': False, 'outgoing': False}
        return monitor

    def get_values(self, avm_data_type):
        return [value for value, _ in self.items[avm_data_type].writes]

    def test_direction_does_not_change_during_a_call(self):
        for events, direction in ((INCOMING_CALL, 'incoming'), (OUTGOING_CALL, 'outgoing')):
            with self.subTest(direction=direction):
                monitor = self.create_monitor(call_direction='generic', call_event='generic')
                for event in events:
                    monitor._parse_line(f'28.12.26 10:00:00;{event}')
                self.assertEqual(self.get_values('call_direction'), [direction])
                self.assertEqual(self.get_values('call_event')[1:], ['connect', 'disconnect'])

    def test_call_is_processed_without_phonebook(self):
        def callback(number):
            self.assertEqual(self.get_values(state), [True], 'state must not wait for the phonebook')
            raise OSError('timeout')

        for event, direction in ((INCOMING_CALL[0], 'incoming'), (OUTGOING_CALL[0], 'outgoing')):
            with self.subTest(direction=direction), self.assertLogs(level='WARNING'):
                caller, state = f'last_caller_{direction}', f'is_call_{direction}'
                monitor = self.create_monitor(callback, **{caller: direction, state: direction})
                monitor._parse_line(f'28.12.26 10:00:00;{event}')
                self.assertEqual(self.get_values(caller), ['0891234567'])


if __name__ == '__main__':
    unittest.main()
