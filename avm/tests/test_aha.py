"""Values and commands of smarthome devices using the AHA-HTTP Interface."""

import unittest
from types import SimpleNamespace
from unittest import mock

from plugins.avm import FritzHome, FritzHomeRest
from plugins.avm.tests.test_plugin_lifecycle import create_plugin


def create_home(home_class=FritzHome):
    plugin = create_plugin()
    connector = SimpleNamespace(
        sid='1234567890abcdef',
        prefixed_host='http://fritz.box',
        verify=False,
        session=mock.Mock(),
        renew_sid=mock.Mock(),
    )
    home = plugin.fritz_home = home_class(connector, 0, plugin)
    home.aha_request = mock.Mock(return_value=None)
    return home


class TestThermostat(unittest.TestCase):
    def test_target_temperature_is_encoded(self):
        home = create_home()
        for temperature, param in ((7.5, 253), (8, 16), (21.5, 43), (27.5, 55), (28, 56), (28.5, 254)):
            with self.subTest(temperature=temperature):
                home.set_target_temperature('1', temperature)
                self.assertEqual(home.aha_request.call_args.kwargs['param'], {'param': param})

    def test_values_read_for_off_and_on_can_be_written(self):
        home = create_home()
        for temperature, param in ((126.5, 253), (127, 254)):
            home.set_target_temperature('1', temperature)
            self.assertEqual(home.aha_request.call_args.kwargs['param'], {'param': param})

    def test_values_read_for_off_and_on_can_be_written_by_rest(self):
        home = create_home(FritzHomeRest)
        home._units = {'1': {'interfaces': {'thermostatInterface': {}}}}
        home._put_unit = mock.Mock()
        for temperature, set_point in (
            (126.5, {'mode': 'off'}),
            (127, {'mode': 'on'}),
            (28, {'mode': 'temperature', 'celsius': 28}),
        ):
            home.set_target_temperature('1', temperature)
            home._put_unit.assert_called_with('1', {'thermostatInterface': {'setPointTemperature': set_point}})


if __name__ == '__main__':
    unittest.main()
