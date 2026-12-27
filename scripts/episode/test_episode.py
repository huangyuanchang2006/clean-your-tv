"""No TV, PIN or network required."""
import sys
import unittest
import time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'kodi/plugin.video.cytusb'))
from episode import Episode


class Fake:
    def __init__(self):
        self.state = dict(status='watching', who=['test'], remainingMinutes=5)
        self.calls = []

    def __call__(self, action=None, pin=None):
        if action:
            self.calls.append(action)
        if action == 'add':
            self.state['remainingMinutes'] += 5
        if action == 'stop':
            self.state['status'] = 'locked'
        return self.state.copy()


class Tests(unittest.TestCase):
    def setUp(self):
        self.api = Fake()
        self.item = Episode('dummy', self.api)

    def test_twelve_minutes(self):
        for minute in range(12):
            self.assertTrue(self.item.tick(lambda: True))
            self.api.state['remainingMinutes'] -= 1
            self.assertGreater(self.api.state['remainingMinutes'], 0)
        self.assertTrue(self.item.finish(True))
        self.assertFalse(self.item.finish(True))
        self.assertEqual(self.api.calls, ['check','add','add','stop'])

    def test_cancel_no_extra(self):
        self.assertFalse(self.item.finish(False))
        self.assertEqual(self.api.calls, ['check'])

    def test_cancel_after_extension(self):
        self.api.state['remainingMinutes'] = 1
        self.item.tick(lambda: True)
        self.assertTrue(self.item.finish(False))

    def test_switched(self):
        self.api.state['who'] = ['different']
        self.assertFalse(self.item.finish(True))
        self.assertNotIn('stop', self.api.calls)

    def test_parent_stop(self):
        self.api.state.update(status='locked', remainingMinutes=None)
        self.assertFalse(self.item.tick(lambda: True))
        self.assertEqual(self.api.calls, ['check'])

    def test_night(self):
        self.api.state.update(lockAt={'at':1},remainingMinutes=1)
        self.assertFalse(self.item.tick(lambda: True))
        self.assertNotIn('add', self.api.calls)

    def test_future_schedule_preserved(self):
        at = int((time.time()+86400)*1000)
        self.api.state.update(lockAt={'at': at}, remainingMinutes=1)
        self.assertTrue(self.item.tick(lambda: True))
        self.assertEqual(self.api.calls, ['check','add'])
        self.assertEqual(self.api.state['lockAt']['at'], at)

    def test_imminent_schedule(self):
        self.api.state.update(lockAt={'at': int((time.time()+50)*1000)}, remainingMinutes=1)
        self.assertFalse(self.item.tick(lambda: True))
        self.assertEqual(self.api.calls, ['check'])

    def test_changed_during_check(self):
        self.api.state['remainingMinutes'] = 1
        self.item.tick(lambda: False)
        self.assertNotIn('add', self.api.calls)


if __name__ == '__main__':
    unittest.main()
