"""Exercise the service's callback order without a running Kodi."""
import sys
import types
import unittest
from unittest.mock import Mock, patch
from test_episode import Fake, Episode

with patch.dict(sys.modules, xbmc=types.SimpleNamespace(Player=object,log=Mock(),LOGINFO=1,LOGWARNING=2),
                xbmcgui=Mock()):
    import episode_kodi as k


class Events(unittest.TestCase):
    def setUp(self):
        self.home = Mock()
        self.home.getProperty.return_value = ''
        self.api = Fake()
        self.player = p = k.EpisodePlayer()
        p.approval = Episode('dummy', self.api)
        p.path = '/usb/one'
        p.isPlayingVideo = Mock(return_value=False)
        p.getPlayingFile = Mock(return_value=p.path)
        single = patch.object(k, 'single', return_value=True)
        single.start()
        self.addCleanup(single.stop)

    def check(self, stops):
        self.player.update_episode(self.home)
        self.assertEqual(self.api.calls.count('stop'), stops)
        self.assertIsNone(self.player.approval)

    def test_duplicate_end(self):
        self.player.onPlayBackEnded()
        self.player.onPlayBackEnded()
        self.check(1)

    def test_stop(self):
        self.player.onPlayBackStopped()
        self.player.onPlayBackEnded()
        self.check(0)

    def test_error(self):
        self.player.onPlayBackError()
        self.check(0)

    def test_replacement(self):
        self.player.onPlayBackEnded()
        self.player.onAVStarted()
        self.check(0)

    def test_playing_replacement(self):
        self.player.isPlayingVideo.return_value = True
        self.player.getPlayingFile.return_value = '/usb/two'
        self.player.onPlayBackEnded()
        self.check(0)

    def test_timeout(self):
        self.player.approval.api = Mock(side_effect=TimeoutError)
        self.player.onPlayBackEnded()
        self.check(0)

    def test_queue_hint(self):
        self.player.isPlayingVideo.return_value = True
        self.player.onQueueNextItem()
        self.player.update_episode(self.home)
        self.assertIsNotNone(self.player.approval)
        self.player.isPlayingVideo.return_value = False
        self.player.onPlayBackEnded()
        self.check(1)
