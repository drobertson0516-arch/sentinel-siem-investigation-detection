"""Validate the modeled detection logic, not native KQL execution."""
from datetime import datetime, timedelta
import unittest

BASE = datetime(2026, 10, 1, 8, 31)
USER = 'mlopez@northstarfinancial.com'
IP = '45.83.64.19'


def event(seconds, result='Failure', user=USER, ip=IP,
          managed=False, location='Amsterdam, NL'):
    return dict(time=BASE + timedelta(seconds=seconds), result=result,
                user=user, ip=ip, managed=managed, location=location)


def detect(events, threshold=5, window=timedelta(minutes=15)):
    alerts = []
    for success in events:
        if success['result'] != 'Success':
            continue
        if not (success['managed'] is False or
                success['location'] not in ('', None, 'Orlando, US')):
            continue
        failures = [e for e in events if e['result'] == 'Failure'
                    and e['user'] == success['user']
                    and e['ip'] == success['ip']
                    and success['time'] - window <= e['time'] < success['time']]
        if len(failures) >= threshold:
            alerts.append((success, len(failures)))
    return alerts


def failures(n=5):
    return [event(i * 60) for i in range(n)]


class DetectionTests(unittest.TestCase):
    def test_01_original(self):
        rows = [event(s) for s in [0,42,78,125,191,266,309,434,543,681,757]]
        alerts = detect(rows + [event(786, 'Success')])
        self.assertEqual(len(alerts), 1)
        self.assertEqual(alerts[0][1], 11)

    def test_02_threshold(self):
        self.assertEqual(len(detect(failures() + [event(300, 'Success')])), 1)

    def test_03_below_threshold(self):
        self.assertFalse(detect(failures(4) + [event(300, 'Success')]))

    def test_04_no_success(self):
        self.assertFalse(detect(failures()))

    def test_05_outside_window(self):
        self.assertFalse(detect(failures() + [event(1200, 'Success')]))

    def test_06_cross_boundary(self):
        rows = [event(s) for s in [600,660,720,750,800]]
        self.assertEqual(len(detect(rows + [event(900, 'Success')])), 1)

    def test_07_normal_managed(self):
        self.assertFalse(detect(failures() + [event(300, 'Success', managed=True, location='Orlando, US')]))

    def test_08_different_ip(self):
        self.assertFalse(detect(failures() + [event(300, 'Success', ip='192.0.2.10')]))

    def test_09_later_failures(self):
        self.assertEqual(len(detect(failures() + [event(300, 'Success'), event(360)])), 1)

    def test_10_unusual_location(self):
        self.assertEqual(len(detect(failures() + [event(300, 'Success', managed=True)])), 1)

    def test_11_unmanaged_device(self):
        self.assertEqual(len(detect(failures() + [event(300, 'Success', location='Orlando, US')])), 1)

    def test_12_different_user(self):
        self.assertFalse(detect(failures() + [event(300, 'Success', user='other@example.com')]))


if __name__ == '__main__':
    unittest.main(verbosity=2)
