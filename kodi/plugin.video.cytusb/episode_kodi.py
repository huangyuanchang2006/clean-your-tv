"""Kodi callbacks enqueue events only. The existing wall service polls them."""
import json
import os
import queue
import time
import xbmc
import xbmcgui
from catalog import volumes
from episode import Episode, request


def notify(msg):
    xbmcgui.Dialog().notification('看完本集', msg, time=4200)


def rpc(method, **params):
    data = dict(jsonrpc='2.0', id=1, method=method, params=params)
    return json.loads(xbmc.executeJSONRPC(json.dumps(data)))['result']


def single():
    props = rpc('Player.GetProperties', playerid=1, properties=['repeat', 'playlistid'])
    if props['repeat'] != 'off':
        return False
    if props['playlistid'] >= 0:
        if rpc('Playlist.GetProperties', playlistid=props['playlistid'], properties=['size'])['size'] > 1:
            return False
    return not rpc('Settings.GetSettingValue', setting='videoplayer.autoplaynextitem')['value']


class EpisodePlayer(xbmc.Player):
    def __init__(self):
        super().__init__()
        self.events = queue.Queue()
        self.approval = None
        self.path = None
        self.poll_at = 0
        self.generation = self.bound = 0

    def onAVStarted(self):
        self.generation += 1
        self.events.put('start')

    def onPlayBackEnded(self):
        self.events.put('end')

    def onPlayBackStopped(self):
        self.events.put('stop')

    def onPlayBackError(self):
        self.events.put('error')

    def onQueueNextItem(self):
        self.events.put('queue')

    def same(self):
        return self.isPlayingVideo() and self.getPlayingFile() == self.path

    def finish(self, ended):
        current, self.approval = self.approval, None
        if not current:
            return
        try:
            stopped = current.finish(ended, lambda: not ended or (
                not self.isPlayingVideo() and self.generation == self.bound))
            xbmc.log('CYT episode stop confirmed=' + str(stopped), xbmc.LOGINFO)
        except Exception:
            stopped = False
        if stopped:
            notify('本次计时已结束')
        elif current.extended or ended:
            notify('视频已结束，计时停止未确认' if ended else '计时停止未确认，请检查家长页面')
        else:
            notify('已取消本集许可')

    def toggle(self):
        if self.approval:
            self.finish(False)
            return
        if not self.isPlayingVideo():
            return
        self.path = self.getPlayingFile()
        if not any(self.path.startswith(root + '/') for root in volumes()):
            notify('目前仅支持直插 U 盘视频')
            return
        if not single():
            notify('请关闭循环和自动连播，并单独播放本集')
            return
        dialog = xbmcgui.Dialog()
        state = request()
        if state.get('status') != 'watching' or not state.get('remainingMinutes'):
            notify('请先在 TV Timer 开始限时观看')
            return
        if not dialog.yesno('看完本集', os.path.basename(self.path) + '\n仅本集可超时。已加时后取消会结束计时。'):
            return
        pin = dialog.input('TV Timer 家长密码', type=xbmcgui.INPUT_ALPHANUM, option=xbmcgui.ALPHANUM_HIDE_INPUT)
        if not pin or not self.same() or not self.events.empty():
            return
        approval = Episode(pin)
        if self.same() and self.events.empty() and single():
            self.bound = self.generation
            self.approval = approval
            xbmc.log('CYT episode approved', xbmc.LOGINFO)
            self.poll_at = 0
            notify('已允许看完本集，按菜单键取消')

    def update_episode(self, home):
        try:
            while not self.events.empty():
                event = self.events.get_nowait()
                xbmc.log('CYT episode event=' + event, xbmc.LOGINFO)
                if self.approval:
                    if event == 'queue' and self.same() and single():
                        continue
                    if event == 'end' and self.isPlayingVideo():
                        # A replacement player is already active. Discard the old approval.
                        self.approval = None
                        notify('播放已改变，请核对计时')
                        continue
                    self.finish(event == 'end')
            if home.getProperty('CYT.Episode'):
                home.clearProperty('CYT.Episode')
                self.toggle()
            if self.approval and time.monotonic() >= self.poll_at:
                self.poll_at = time.monotonic() + 3
                if not self.isPlayingVideo():
                    # Kodi may clear the filename just before onPlayBackEnded.
                    return
                if not self.same() or not single():
                    self.finish(False)
                elif not self.approval.tick(lambda: self.same() and self.events.empty()):
                    self.approval = None
                    notify('计时状态改变，本集许可已结束')
        except Exception as exc:
            xbmc.log('CYT episode ' + type(exc).__name__, xbmc.LOGWARNING)
            self.finish(False)
            notify('请检查单集播放、家长密码和 TV Timer 状态')
