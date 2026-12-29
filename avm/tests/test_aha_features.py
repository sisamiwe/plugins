"""Groups, unknown values, event times, blinds, templates and triggers of the AHA-HTTP Interface."""

import unittest
from xml.etree import ElementTree

from plugins.avm import FritzHome
from plugins.avm.tests.test_aha import create_home

GROUP = 'grp1'

# thermostat and temperature sensor, alarm sensor, button, power meter
FUNCTIONS = 0x0010 | 0x0020 | 0x0040 | 0x0080 | 0x0100


def create_node(content='', ain='1', tag='device', functions=FUNCTIONS):
    return ElementTree.fromstring(
        f'<{tag} identifier="{ain}" id="16" functionbitmask="{functions}" fwversion="1" manufacturer="AVM" '
        f'productname=""><present>1</present><name>{ain}</name>{content}</{tag}>'
    )


def create_device(content, **kwargs):
    return FritzHome.FritzhomeDevice(create_home(), node=create_node(content, **kwargs))


class TestGroups(unittest.TestCase):
    def test_devices_and_groups_are_read(self):
        home = create_home()
        root = ElementTree.Element('devicelist')
        root.extend((create_node(functions=0x0200), create_node(ain=GROUP, tag='group', functions=0x0200)))
        home.aha_request.return_value = root
        self.assertTrue(home.update_devices())
        self.assertEqual(list(home.get_devices_as_dict()), ['1', GROUP])


class TestUnknownValues(unittest.TestCase):
    def test_thermostat_without_hkr(self):
        device = create_device('')
        self.assertIsNone(device.target_temperature)

    def test_empty_values_are_unknown(self):
        device = create_device(
            '<hkr><tist/><tsoll/><komfort/><absenk/><battery/><batterylow/><errorcode/><lock/></hkr>'
            '<powermeter><power/><voltage/><energy/></powermeter>'
        )
        for name in (
            'current_temperature',
            'target_temperature',
            'temperature_comfort',
            'temperature_reduced',
            'battery_level',
            'battery_low',
            'errorcode',
            'lock',
            'power',
            'voltage',
            'current',
            'energy',
        ):
            with self.subTest(name=name):
                self.assertIsNone(getattr(device, name))

    def test_zero_is_a_value(self):
        device = create_device(
            '<hkr><errorcode>0</errorcode><battery>0</battery></hkr>'
            '<powermeter><power>0</power><voltage>230000</voltage><energy>0</energy></powermeter>'
        )
        self.assertEqual(
            (device.errorcode, device.battery_level, device.power, device.current, device.energy), (0, 0, 0, 0, 0)
        )


if __name__ == '__main__':
    unittest.main()
